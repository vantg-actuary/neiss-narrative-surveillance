"""Run one emergence detector prospectively over the monthly NEISS counts and score it.

At each month t the detector sees only cases treated up to t. It compares the last `recent`
months with the `base` months before them and raises an alert for a unit (a term or a product
code) whose rate has risen. Alerts are then matched to the hazard list and scored against the
documented reference dates.

Usage:
  python run_detector.py --counts <dir> --hazards hazards.json --refs reference_dates.csv
         --unit terms|unigrams|codes --method burst|naive --out <run_dir> [options]
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.stats import binom


def bh_reject(p, q):
    """Benjamini-Hochberg: boolean mask of rejected hypotheses at level q."""
    n = len(p)
    if n == 0:
        return np.zeros(0, dtype=bool)
    order = np.argsort(p)
    passed = p[order] <= q * (np.arange(1, n + 1) / n)
    k = np.flatnonzero(passed).max() + 1 if passed.any() else 0
    out = np.zeros(n, dtype=bool)
    out[order[:k]] = True
    return out


def month_end(label):
    return (pd.Period(label, freq="M").to_timestamp(how="end")).normalize()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--counts", required=True)
    ap.add_argument("--hazards", required=True)
    ap.add_argument("--refs", required=True)
    ap.add_argument("--unit", choices=["terms", "unigrams", "codes"], required=True)
    ap.add_argument("--method", choices=["burst", "naive"], default="burst")
    ap.add_argument("--recent", type=int, default=12)
    ap.add_argument("--base", type=int, default=36)
    ap.add_argument("--min-base", type=int, default=24)
    ap.add_argument("--min-count", type=int, default=5)
    ap.add_argument("--min-psu", type=int, default=3)
    ap.add_argument("--rr", type=float, default=2.0)
    ap.add_argument("--q", type=float, default=0.05)
    ap.add_argument("--fdr", type=int, default=1, help="1: Benjamini-Hochberg at q; 0: p <= q per unit")
    ap.add_argument("--refractory", type=int, default=36)
    ap.add_argument("--term-share", type=float, default=0.5)
    ap.add_argument("--code-share", type=float, default=0.25)
    ap.add_argument("--release-lag", type=int, default=0,
                    help="1: date each alert at 30 April of the year after the data month")
    ap.add_argument("--sets", default="confirmatory",
                    help="comma list of values of the 'set' column of the reference file to score")
    ap.add_argument("--seed", type=int, default=0, help="unused: the detectors are deterministic")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t0 = time.time()

    cdir, out = Path(a.counts), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    months = json.loads((cdir / "months.json").read_text())
    docs = pd.read_parquet(cdir / "docs.parquet")
    m = docs["m"].to_numpy()
    psu = docs["psu"].astype(str).to_numpy()
    kind = "codes" if a.unit == "codes" else "terms"
    X = sparse.load_npz(cdir / ("%s_X.npz" % kind)).tocsc()
    vocab = np.array(json.loads((cdir / ("%s_vocab.json" % kind)).read_text()))
    if a.unit == "unigrams":
        keep = np.array([" " not in v for v in vocab])
        X, vocab = X[:, np.flatnonzero(keep)], vocab[keep]
    H = sparse.load_npz(cdir / "hazard_match.npz").tocsc()
    hazard_ids = json.loads((cdir / "hazard_ids.json").read_text())
    n_months = len(months)

    # month x unit counts (number of cases), and cases per month
    G = sparse.csr_matrix((np.ones(len(m), dtype=np.int32), (m, np.arange(len(m)))), shape=(n_months, len(m)))
    M = (G @ X.astype(np.int32)).tocsr()
    N = np.bincount(m, minlength=n_months).astype(float)
    # cases are sorted by date, so each month is a contiguous block of rows
    starts = np.searchsorted(m, np.arange(n_months), side="left")
    ends = np.searchsorted(m, np.arange(n_months), side="right")
    Xr = X.tocsr()
    Hd = np.asarray(H.todense()).astype(bool)

    first_t = a.recent + a.min_base - 1
    last_alert = {}
    alerts = []
    for t in range(first_t, n_months):
        r0 = t - a.recent + 1
        b0 = max(0, r0 - a.base)
        rec = np.asarray(M[r0:t + 1].sum(axis=0)).ravel()
        n_rec = N[r0:t + 1].sum()
        if a.method == "naive":
            b0 = max(0, r0 - a.recent)   # the naive rule compares with the previous window of equal length
        bas = np.asarray(M[b0:r0].sum(axis=0)).ravel()
        n_bas = N[b0:r0].sum()
        cand = np.flatnonzero(rec >= a.min_count)
        if len(cand) == 0:
            continue
        rr = (rec[cand] / n_rec) / ((bas[cand] + 0.5) / n_bas)
        if a.method == "naive":
            hit = cand[rr >= a.rr]
            pvals = np.full(len(hit), np.nan)
            rrs = rr[rr >= a.rr]
        else:
            # under no change, the recent count is binomial given the total over both windows
            p0 = n_rec / (n_rec + n_bas)
            pv = binom.sf(rec[cand] - 1, rec[cand] + bas[cand], p0)
            sig = bh_reject(pv, a.q) if a.fdr else (pv <= a.q)
            sel = sig & (rr >= a.rr)
            hit, pvals, rrs = cand[sel], pv[sel], rr[sel]
        if len(hit) == 0:
            continue
        rows = slice(starts[r0], ends[t])
        sub = Xr[rows][:, hit].tocsc()
        psu_win = psu[rows]
        hz_win = Hd[rows]
        expected = n_rec * bas[hit] / max(n_bas, 1.0)
        for j, u in enumerate(hit):
            # a unit that has alerted stays silent for `refractory` months, counted from that alert
            if t - last_alert.get(u, -10 ** 9) <= a.refractory:
                continue
            idx = sub.indices[sub.indptr[j]:sub.indptr[j + 1]]
            n_psu = len(set(psu_win[idx]))
            if a.method == "burst" and n_psu < a.min_psu:
                continue
            last_alert[u] = t
            hz_counts = hz_win[idx].sum(axis=0)
            if kind == "terms":
                share = hz_counts / max(len(idx), 1)
                matched = [hazard_ids[k] for k in np.flatnonzero(share >= a.term_share)]
            else:
                excess = max(rec[u] - expected[j], 1.0)
                matched = [hazard_ids[k] for k in np.flatnonzero(hz_counts / excess >= a.code_share)]
            alerts.append({"month": months[t], "t": t, "unit": str(vocab[u]), "recent": int(rec[u]),
                           "base": int(bas[u]), "rr": round(float(rrs[j]), 2),
                           "p": None if np.isnan(pvals[j]) else float(pvals[j]),
                           "n_psu": n_psu, "hazards": ";".join(matched)})

    al = pd.DataFrame(alerts, columns=["month", "t", "unit", "recent", "base", "rr", "p", "n_psu", "hazards"])
    # alerts raised in the same month that share a word are one item for a human reviewer
    group_id, groups = {}, 0
    for month, g in al.groupby("month", sort=True):
        parent = {}

        def find(x):
            while parent.setdefault(x, x) != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for i, unit in zip(g.index, g["unit"]):
            toks = unit.split(" ") if kind == "terms" else [unit]
            for tok in toks:
                parent[find(("tok", tok))] = find(("row", i))
        roots = {}
        for i in g.index:
            r = find(("row", i))
            if r not in roots:
                roots[r] = groups
                groups += 1
            group_id[i] = roots[r]
    al["group"] = pd.Series(group_id) if len(al) else []
    if a.release_lag:
        al["alert_date"] = [pd.Timestamp(int(mo[:4]) + 1, 4, 30) for mo in al["month"]]
    else:
        al["alert_date"] = [month_end(mo) for mo in al["month"]]
    al.to_csv(out / "alerts.csv", index=False)

    refs = pd.read_csv(a.refs, parse_dates=["reference_date"])
    refs = refs[refs["reference_date"].notna()]
    refs = refs[refs["set"].isin(a.sets.split(","))]
    rows_h = []
    for _, r in refs.iterrows():
        mine = al[al["hazards"].str.split(";").apply(lambda xs: r["hazard"] in xs)] if len(al) else al
        first = mine["alert_date"].min() if len(mine) else pd.NaT
        lead = (r["reference_date"] - first).days / 30.44 if pd.notna(first) else np.nan
        rows_h.append({"hazard": r["hazard"], "name": r["name"], "reference_date": r["reference_date"].date(),
                       "first_alert": first.date() if pd.notna(first) else "",
                       "first_alert_unit": mine.sort_values("alert_date")["unit"].iloc[0] if len(mine) else "",
                       "lead_months": round(lead, 1) if pd.notna(lead) else "",
                       "detected_any": bool(len(mine)), "detected_before": bool(pd.notna(lead) and lead > 0),
                       "detected_12m": bool(pd.notna(lead) and lead >= 12)})
    hz = pd.DataFrame(rows_h)
    hz.to_csv(out / "hazards_scored.csv", index=False)

    first_month = months[first_t]
    years = (n_months - first_t) / 12.0
    leads = pd.to_numeric(hz.loc[hz["detected_before"], "lead_months"]) if len(hz) else pd.Series(dtype=float)
    n = max(len(hz), 1)
    metrics = {
        "n_hazards": int(len(hz)),
        "n_detected_any": int(hz["detected_any"].sum()) if len(hz) else 0,
        "n_detected_before": int(hz["detected_before"].sum()) if len(hz) else 0,
        "n_detected_12m": int(hz["detected_12m"].sum()) if len(hz) else 0,
        "recall_before": round(float(hz["detected_before"].sum()) / n, 4) if len(hz) else None,
        "recall_12m": round(float(hz["detected_12m"].sum()) / n, 4) if len(hz) else None,
        "median_lead_months": round(float(leads.median()), 1) if len(leads) else None,
        "alerts_total": int(len(al)),
        "alert_groups_total": int(al["group"].nunique()) if len(al) else 0,
        "alerts_per_year": round(len(al) / years, 2),
        "alert_groups_per_year": round((al["group"].nunique() if len(al) else 0) / years, 2),
        "first_evaluated_month": first_month, "last_month": months[-1], "n_units": int(X.shape[1]),
        "seconds": round(time.time() - t0, 1),
    }
    # the run tracker reads numeric metrics named test/<name>; a metric with no value is left out
    numeric = {"test/" + k: v for k, v in metrics.items() if isinstance(v, (int, float))}
    (out / "metrics.json").write_text(json.dumps(numeric, indent=1))
    (out / "summary.json").write_text(json.dumps(metrics, indent=1))
    print(json.dumps(metrics))


if __name__ == "__main__":
    main()
