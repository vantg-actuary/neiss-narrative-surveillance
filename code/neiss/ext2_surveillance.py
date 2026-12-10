"""Y4: surveillance-standard count detectors (EARS C1, C2, C3 and a standardised CUSUM) on terms and product codes.

Definitions fixed in extension_protocol.md, addendum 2, transposed from days to months:
  C1 = (y_t - mean)/sd over t-7..t-1, alert when > 3
  C2 = (y_t - mean)/sd over t-9..t-3, alert when > 3
  C3 = sum_{i=t-2..t} max(0, C2_i - 1), alert when > 2
  CUSUM: z_t = (y_t - mean)/sd over t-38..t-3 (at least 24 months), S_t = max(0, S_{t-1} + z_t - 0.5), alert when S_t > 4,
         S reset to 0 after an alert
  sd = sample standard deviation floored at 1 case. A unit is eligible when it has at least 5 cases in the 12 months
  ending at t. Then, as in the planned detectors: 36-month silence after an alert, the hazard matching rules, alert
  groups (same month, shared word), dating at the end of the data month, evaluated months 1999-12 to 2024-12.
Outputs: a frontier (top K groups per month by the largest statistic) and the textbook-threshold metrics, plus
paired sign tests against the burst detector's p-value ranking at K = 1, 2, 5 (24 tests, Holm).

Usage: python ext2_surveillance.py
"""
import json
import time

import numpy as np
import pandas as pd
from scipy import sparse

from ext2_common import (BUDGETS, COUNTS, OUT, TEST_BUDGETS, holm, load_refs, names, paired_bootstrap, sign_test)

RECENT, BASE, MIN_COUNT, REFRACTORY, FIRST_T = 12, 36, 5, 36, 35
SD_FLOOR, K_CUSUM, H_CUSUM = 1.0, 0.5, 4.0
METHODS = ["EARS C1", "EARS C2", "EARS C3", "CUSUM"]


def month_end(label):
    return pd.Period(label, freq="M").to_timestamp(how="end").normalize()


def window_stats(C, C2c, t, lo, hi):
    """mean and floored sd of rows lo..hi-1 of the counts, from cumulative sums C (y) and C2c (y^2)."""
    n = hi - lo
    s1 = C[hi] - C[lo]
    s2 = C2c[hi] - C2c[lo]
    mean = s1 / n
    var = np.maximum(s2 - s1 * s1 / n, 0) / max(n - 1, 1)
    return mean, np.maximum(np.sqrt(var), SD_FLOOR)


def detect(M, months):
    """Alerts (t, unit, method, statistic) of the four methods; M is dense months x units."""
    n_months, n_units = M.shape
    C = np.vstack([np.zeros((1, n_units), np.float64), np.cumsum(M, axis=0, dtype=np.float64)])
    C2c = np.vstack([np.zeros((1, n_units), np.float64), np.cumsum(M.astype(np.float64) ** 2, axis=0)])
    last = {m: np.full(n_units, -10 ** 6) for m in METHODS}
    c2_hist = [np.zeros(n_units), np.zeros(n_units)]
    S = np.zeros(n_units)
    out = []
    for t in range(9, n_months):
        y = M[t].astype(np.float64)
        eligible = (C[t + 1] - C[max(0, t - RECENT + 1)]) >= MIN_COUNT
        m1, s1 = window_stats(C, C2c, t, t - 7, t)
        m2, s2 = window_stats(C, C2c, t, t - 9, t - 2)
        c1 = (y - m1) / s1
        c2 = (y - m2) / s2
        c3 = np.maximum(0, c2 - 1) + np.maximum(0, c2_hist[-1] - 1) + np.maximum(0, c2_hist[-2] - 1)
        c2_hist = [c2_hist[-1], c2]
        stats = {"EARS C1": (c1, c1 > 3), "EARS C2": (c2, c2 > 3), "EARS C3": (c3, c3 > 2)}
        lo = max(0, t - 38)
        if (t - 2) - lo >= 24:
            mc, sc = window_stats(C, C2c, t, lo, t - 2)
            S = np.maximum(0, S + (y - mc) / sc - K_CUSUM)
            cus_alarm = S > H_CUSUM
            stats["CUSUM"] = (S.copy(), cus_alarm)
            S[cus_alarm] = 0.0
        if t < FIRST_T:
            continue
        for meth, (stat, alarm) in stats.items():
            hit = np.flatnonzero(alarm & eligible & (t - last[meth] > REFRACTORY))
            last[meth][hit] = t
            for u in hit:
                out.append((t, int(u), meth, float(stat[u])))
    return pd.DataFrame(out, columns=["t", "u", "method", "stat"])


def hazard_windows(X, H, m, n_months):
    """For each hazard: dict unit -> cumulative monthly counts of cases with the unit that match the hazard."""
    res = []
    for k in range(H.shape[1]):
        rows = H[:, k].indices
        if len(rows) == 0:
            res.append({})
            continue
        Xh = X[rows].tocsc()
        cols = np.flatnonzero(np.diff(Xh.indptr))
        G = sparse.csr_matrix((np.ones(len(rows)), (m[rows], np.arange(len(rows)))), shape=(n_months, len(rows)))
        D = (G @ Xh[:, cols]).toarray()
        Cd = np.vstack([np.zeros((1, len(cols))), np.cumsum(D, axis=0)])
        res.append({"cols": {int(c): i for i, c in enumerate(cols)}, "C": Cd})
    return res


def group_alerts(al, vocab, kind):
    gid, n = {}, 0
    for t, g in al.groupby("t", sort=True):
        parent = {}

        def find(x):
            while parent.setdefault(x, x) != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for i, u in zip(g.index, g["u"]):
            toks = vocab[u].split(" ") if kind == "terms" else [vocab[u]]
            for tok in toks:
                parent[find(("tok", tok))] = find(("row", i))
        roots = {}
        for i in g.index:
            r = find(("row", i))
            if r not in roots:
                roots[r] = n
                n += 1
            gid[i] = roots[r]
    return pd.Series(gid)


def score_groups(groups, refs, keep):
    rows = []
    kept = groups[keep]
    for _, r in refs.iterrows():
        mine = kept[kept["hazard_list"].apply(lambda xs: r["hazard"] in xs)]
        first = mine["alert_date"].min() if len(mine) else pd.NaT
        lead = (r["reference_date"] - first).days / 30.44 if pd.notna(first) else np.nan
        rows.append({"hazard": r["hazard"], "lead": lead, "any": pd.notna(first),
                     "flagged": bool(pd.notna(lead) and lead > 0), "m12": bool(pd.notna(lead) and lead >= 12)})
    return pd.DataFrame(rows).set_index("hazard")


def run_unit(kind, refs, hazard_ids, months, docs_m, n_months):
    t0 = time.time()
    X = sparse.load_npz(COUNTS / ("%s_X.npz" % kind)).tocsr()
    vocab = json.loads((COUNTS / ("%s_vocab.json" % kind)).read_text())
    H = sparse.load_npz(COUNTS / "hazard_match.npz").tocsc()
    G = sparse.csr_matrix((np.ones(len(docs_m), dtype=np.int32), (docs_m, np.arange(len(docs_m)))), shape=(n_months, len(docs_m)))
    M = (G @ X.astype(np.int32)).toarray().astype(np.float32)
    N = np.bincount(docs_m, minlength=n_months).astype(float)
    al = detect(M, months)
    print(kind, "alerts", len(al), "in %.0f s" % (time.time() - t0), flush=True)
    hw = hazard_windows(X, H, docs_m, n_months)
    CM = np.vstack([np.zeros((1, M.shape[1])), np.cumsum(M, axis=0, dtype=np.float64)])
    t, u = al["t"].to_numpy(), al["u"].to_numpy()
    r0 = t - RECENT + 1
    rec = CM[t + 1, u] - CM[r0, u]
    b0 = np.maximum(0, r0 - BASE)
    bas = CM[r0, u] - CM[b0, u]
    Nc = np.concatenate([[0], np.cumsum(N)])
    n_rec, n_bas = Nc[t + 1] - Nc[r0], Nc[r0] - Nc[b0]
    excess = np.maximum(rec - n_rec * bas / np.maximum(n_bas, 1.0), 1.0)
    matched = [[] for _ in range(len(al))]
    for k, h in enumerate(hazard_ids):
        if not hw[k]:
            continue
        cols, Cd = hw[k]["cols"], hw[k]["C"]
        for i in range(len(al)):
            j = cols.get(int(u[i]))
            if j is None:
                continue
            hz = Cd[t[i] + 1, j] - Cd[r0[i], j]
            share = hz / max(rec[i], 1) if kind == "terms" else hz / excess[i]
            if share >= (0.5 if kind == "terms" else 0.25):
                matched[i].append(h)
    al["hazard_list"] = matched
    al["rec"] = rec
    rows, per_k = [], {}
    years = (n_months - FIRST_T) / 12.0
    for meth in METHODS:
        a = al[al["method"] == meth].copy()
        a["group"] = group_alerts(a, vocab, kind)
        g = a.groupby("group").agg(t=("t", "first"), stat=("stat", "max"), rec=("rec", "max"),
                                   hazard_list=("hazard_list", lambda xs: sorted({h for x in xs for h in x})))
        g["month"] = [months[x] for x in g["t"]]
        g["alert_date"] = [month_end(x) for x in g["month"]]
        name = "%s, %s" % (meth, "terms" if kind == "terms" else "product codes")
        ph = score_groups(g, refs, np.ones(len(g), bool))
        leads = ph.loc[ph["flagged"], "lead"]
        rows.append({"detector": name, "K": "all", "alerts_per_year": round(len(a) / years, 1),
                     "groups_per_year": round(len(g) / years, 1), "any": int(ph["any"].sum()), "flagged": int(ph["flagged"].sum()),
                     "m12": int(ph["m12"].sum()), "median_lead": round(float(leads.median()), 1) if len(leads) else None,
                     "flagged_hazards": names(ph.index[ph["flagged"]])})
        per_k[(name, "all")] = ph
        ranked = g.sort_values(["t", "stat", "rec"], ascending=[True, False, False])
        rank = ranked.groupby("t").cumcount() + 1
        for k in BUDGETS:
            keep = pd.Series(False, index=g.index)
            keep.loc[rank.index[rank.to_numpy() <= k]] = True
            ph = score_groups(g, refs, keep.to_numpy())
            leads = ph.loc[ph["flagged"], "lead"]
            rows.append({"detector": name, "K": k, "alerts_per_year": None, "groups_per_year": round(keep.sum() / years, 1),
                         "any": int(ph["any"].sum()), "flagged": int(ph["flagged"].sum()), "m12": int(ph["m12"].sum()),
                         "median_lead": round(float(leads.median()), 1) if len(leads) else None,
                         "flagged_hazards": names(ph.index[ph["flagged"]])})
            per_k[(name, k)] = ph
        print(rows[-len(BUDGETS) - 1], flush=True)
    return rows, per_k


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    refs = load_refs()
    months = json.loads((COUNTS / "months.json").read_text())
    hazard_ids = json.loads((COUNTS / "hazard_ids.json").read_text())
    docs_m = pd.read_parquet(COUNTS / "docs.parquet", columns=["m"])["m"].to_numpy()
    n_months = len(months)
    rows, per_k = [], {}
    for kind in ("codes", "terms"):
        r, p = run_unit(kind, refs, hazard_ids, months, docs_m, n_months)
        rows += r
        per_k.update(p)
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "surveillance_baselines.csv", index=False)
    long = []
    for (name, k), ph in per_k.items():
        for h, r in ph.iterrows():
            long.append({"detector": name, "K": k, "hazard": h, "flagged": r["flagged"], "m12": r["m12"], "lead": r["lead"]})
    pd.DataFrame(long).to_csv(OUT / "surveillance_per_hazard.csv", index=False)
    ref = pd.read_csv(OUT / "per_hazard_rankings.csv")
    tests = []
    for name in dict.fromkeys(n for n, _ in per_k):
        for k in TEST_BUDGETS:
            A = per_k[(name, k)]["flagged"]
            B = ref[(ref.ranking == "p value") & (ref.K == k)].set_index("hazard")["flagged"].reindex(A.index).astype(bool)
            n10, n01, p, pmin = sign_test(A, B)
            lo, hi = paired_bootstrap(A.to_numpy(), B.to_numpy())
            tests.append({"detector": name, "K": k, "detector_flagged": int(A.sum()), "burst_p_flagged": int(B.sum()),
                          "detector_only": names(A.index[A & ~B]), "burst_only": names(A.index[~A & B]),
                          "p_sign": p, "p_min": pmin, "boot_lo": lo, "boot_hi": hi})
    for t, q in zip(tests, holm([t["p_sign"] for t in tests])):
        t["p_holm"] = q
    tests = pd.DataFrame(tests)
    tests.to_csv(OUT / "surveillance_tests.csv", index=False)
    lines = ["# Y4. Surveillance-standard count detectors (exploratory)", "",
             "Definitions: extension_protocol.md, addendum 2. Files: `surveillance_baselines.csv`, `surveillance_per_hazard.csv`, `surveillance_tests.csv`. For reference (planned runs): term burst detector 15 any, 8 flagged, 5 at 12+, 1,055.6 groups per year; burst on product codes 4, 2, 0, 12.2; burst p-value ranking at K = 1, 2, 5: 2, 3, 3 flagged.", "",
             "## At the textbook thresholds", "", "| Detector | Alerts per year | Groups per year | Any | Flagged | 12+ | Median lead | Flagged hazards |", "|---|---|---|---|---|---|---|---|"]
    for _, r in res[res.K == "all"].iterrows():
        lines.append("| %s | %s | %s | %d | %d | %d | %s | %s |" % (r.detector, r.alerts_per_year, r.groups_per_year, r["any"], r.flagged, r.m12, r.median_lead, r.flagged_hazards))
    lines += ["", "## Matched-workload frontier (top K groups per month by the largest statistic): flagged before reference", "",
              "| Detector | " + " | ".join("K=%d" % k for k in BUDGETS) + " |", "|---|" + "---|" * len(BUDGETS)]
    for name in res.detector.unique():
        d = res[(res.detector == name) & (res.K != "all")]
        lines.append("| %s | %s |" % (name, " | ".join("%d (%.0f/yr)" % (r.flagged, r.groups_per_year) for _, r in d.iterrows())))
    lines += ["", "## Against the burst detector's p-value ranking at the same K (Holm over 24)", "",
              "| Detector | K | Detector | Burst p | Detector only | Burst only | p | min p | Holm p | diff (95% bootstrap) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in tests.iterrows():
        lines.append("| %s | %d | %d | %d | %s | %s | %.3f | %.3f | %.3f | %+.2f to %+.2f |" % (
            r.detector, r.K, r.detector_flagged, r.burst_p_flagged, r.detector_only or "none", r.burst_only or "none",
            r.p_sign, r.p_min, r.p_holm, r.boot_lo, r.boot_hi))
    (OUT / "surveillance.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
