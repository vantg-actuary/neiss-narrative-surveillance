"""Z2: alert-group size and relabelling (addendum 3; review X-M1).

Arms: (a) current X1 groups and labels; (b) top-term labels and top-term credit; (c) groups of 50 or more terms split
into one unit per alert, with features recomputed by the X1 feature formulas. Forward GB (X1 settings) and the
p-value ranking at K = 1, 2, 5 units per month; sign tests GB vs p value (Holm over the 9).

Usage: python ext3_relabel.py
"""
import json

import numpy as np
import pandas as pd
from scipy import sparse

from alert_features import ADMITTED, RECENT, entropy_and_top
from ext2_common import (COUNTS, OUT3, TABLE, TEST_BUDGETS, holm, load_groups, load_refs, names, per_hazard, run_dir,
                         sign_test, topk)
from ext2_robust import SETTINGS, forward
from rank_alerts import BASE

SPLIT_AT = 50
YEARS = 301 / 12.0


def unit_features(al_rows, ctx):
    """X1 feature formulas for single-alert units (one row of alerts.csv each)."""
    X, col, starts, ends, first_month, code, diag, admitted, male, age, nlen = ctx
    out = []
    for _, a in al_rows.iterrows():
        t, j = int(a["t"]), col[a["unit"]]
        lo, hi = starts[t - RECENT + 1], ends[t]
        idx = X.indices[X.indptr[j]:X.indptr[j + 1]]
        idx = idx[(idx >= lo) & (idx < hi)]
        code_h, code_top, top_code = entropy_and_top(code[idx])
        diag_h, diag_top, _ = entropy_and_top(diag[idx])
        p = max(float(a["p"]), 1e-300)
        out.append({"month": a["month"], "t": t, "alert_date": a["alert_date"], "top_term": a["unit"],
                    "hazards": a["hazards"], "log_rr_max": float(np.log(a["rr"])), "neg_log10_p_min": float(-np.log10(p)),
                    "recent_max": int(a["recent"]), "recent_sum": int(a["recent"]), "base_max": int(a["base"]), "n_terms": 1,
                    "share_terms_new": float(a["base"] == 0), "months_since_first_seen": int(t - first_month[j]),
                    "n_psu_max": int(a["n_psu"]), "psu_per_case": float(a["n_psu"] / max(a["recent"], 1)),
                    "code_top_share": code_top, "code_entropy": code_h, "diag_top_share": diag_top, "diag_entropy": diag_h,
                    "share_admitted": float(admitted[idx].mean()) if len(idx) else 0.0,
                    "age_mean": float(np.nanmean(age[idx])) if len(idx) else 0.0,
                    "share_under5": float((age[idx] < 5).mean()) if len(idx) else 0.0,
                    "share_male": float(male[idx].mean()) if len(idx) else 0.0,
                    "rel_narrative_len": float(nlen[idx].mean() / nlen[lo:hi].mean()) if len(idx) else 1.0,
                    "term_chars": len(a["unit"]), "is_bigram": int(" " in a["unit"])})
    return pd.DataFrame(out)


def context():
    docs = pd.read_parquet(COUNTS / "docs.parquet")
    m = docs["m"].to_numpy()
    tab = pd.read_parquet(TABLE, columns=["date", "case", "product_1", "diagnosis", "disposition", "sex", "age_years",
                                          "narrative"]).sort_values(["date", "case"]).reset_index(drop=True)
    assert (tab["case"].to_numpy() == docs["case"].to_numpy()).all()
    X = sparse.load_npz(COUNTS / "terms_X.npz").tocsc()
    col = {v: j for j, v in enumerate(json.loads((COUNTS / "terms_vocab.json").read_text()))}
    n_months = int(m.max()) + 1
    starts = np.searchsorted(m, np.arange(n_months), side="left")
    ends = np.searchsorted(m, np.arange(n_months), side="right")
    first_row = np.where(np.diff(X.indptr) > 0, X.indices[np.minimum(X.indptr[:-1], len(X.indices) - 1)], -1)
    first_month = np.where(first_row >= 0, m[np.clip(first_row, 0, None)], -1)
    return (X, col, starts, ends, first_month, tab["product_1"].astype(str).to_numpy(), tab["diagnosis"].astype(str).to_numpy(),
            tab["disposition"].astype(str).isin(ADMITTED).to_numpy(), (tab["sex"].astype(str) == "1").to_numpy(),
            tab["age_years"].to_numpy(float), tab["narrative"].str.len().to_numpy(float))


def evaluate(df, refs, ref_date, arm):
    df = df.reset_index(drop=True)
    df["year"] = df["month"].str[:4].astype(int)
    X = df[BASE].to_numpy(float)
    s, years, ap = forward(df, X, ref_date, SETTINGS["X1 repro"])
    rows, per = [], {}
    for name, score in (("GB forward", s), ("p value", df["neg_log10_p_min"].to_numpy())):
        for k in TEST_BUDGETS:
            keep = topk(df, score, k)
            ph = per_hazard(df[keep], refs)
            per[(name, k)] = ph
            nt = df.loc[keep, "n_terms"]
            rows.append({"arm": arm, "ranking": name, "K": k, "units_per_year": round(keep.sum() / YEARS, 1),
                         "terms_per_year": round(nt.sum() / YEARS, 1), "median_terms": float(nt.median()), "max_terms": int(nt.max()),
                         "flagged": int(ph["flagged"].sum()), "m12": int(ph["m12"].sum()),
                         "flagged_hazards": names(ph.index[ph["flagged"]])})
    return rows, per, {"arm": arm, "units": int(len(df)), "positives": int(df["label"].sum()), "first_model_year": years[0], "ap": round(ap, 3)}


def main():
    OUT3.mkdir(parents=True, exist_ok=True)
    g, refs = load_groups(), load_refs()
    refs_all = load_refs(confirmatory=False)
    ref_date = dict(zip(refs_all["hazard"], refs_all["reference_date"]))
    known = set(ref_date)
    al = pd.read_csv(run_dir("E2-A1-D1-s0") / "alerts.csv", parse_dates=["alert_date"])
    al["hazards"] = al["hazards"].fillna("")
    keep_cols = list(dict.fromkeys(["month", "group", "t", "alert_date", "top_term", "hazards", "label", "recent_max"] + BASE))
    base = g[keep_cols].copy()
    base["hazard_list"] = base["hazards"].fillna("").apply(lambda x: [h for h in x.split(";") if h])

    # arm (b): top-term labels and credit
    top = al.set_index(["month", "unit"])["hazards"]
    b = base.copy()
    b["hazards"] = [top.get((mo, tt), "") for mo, tt in zip(b["month"], b["top_term"])]
    b["hazard_list"] = b["hazards"].apply(lambda x: [h for h in x.split(";") if h])
    b["label"] = b["hazard_list"].apply(lambda xs: int(any(h in known for h in xs)))

    # arm (c): split groups of SPLIT_AT or more terms into single-alert units
    big = base[base["n_terms"] >= SPLIT_AT][["month", "group"]]
    ctx = context()
    al_big = al.merge(big, on=["month", "group"])
    units = unit_features(al_big, ctx)
    units["hazard_list"] = units["hazards"].apply(lambda x: [h for h in x.split(";") if h])
    units["label"] = units["hazard_list"].apply(lambda xs: int(any(h in known for h in xs)))
    units["alert_date"] = pd.to_datetime(units["alert_date"])
    # formula check on small groups of one alert: recomputed features must equal the X1 file
    single = base[base["n_terms"] == 1].sample(200, random_state=0)
    chk = unit_features(al.merge(single[["month", "group"]], on=["month", "group"]), ctx).set_index(["month", "top_term"])
    ref = single.set_index(["month", "top_term"])[BASE]
    max_diff = float(np.nanmax(np.abs(chk.loc[ref.index, BASE].to_numpy(float) - ref.to_numpy(float))))
    c = pd.concat([base[base["n_terms"] < SPLIT_AT], units[[c_ for c_ in base.columns if c_ in units.columns]]], ignore_index=True)

    rows, tests, meta = [], [], []
    for arm, df in (("a current", base), ("b top-term labels", b), ("c split groups of 50+", c)):
        r, per, mt = evaluate(df, refs, ref_date, arm)
        rows += r
        meta.append(mt)
        for k in TEST_BUDGETS:
            A, B = per[("GB forward", k)]["flagged"], per[("p value", k)]["flagged"]
            n10, n01, p, pmin = sign_test(A, B)
            tests.append({"arm": arm, "K": k, "gb": int(A.sum()), "p_value": int(B.sum()), "gb_only": names(A.index[A & ~B]),
                          "p_only": names(A.index[~A & B]), "p": p, "p_min": pmin})
        print(mt, flush=True)
    for t, q in zip(tests, holm([t["p"] for t in tests])):
        t["p_holm"] = q
    res, tests = pd.DataFrame(rows), pd.DataFrame(tests)
    res.to_csv(OUT3 / "relabel.csv", index=False)
    tests.to_csv(OUT3 / "relabel_tests.csv", index=False)
    meta = pd.DataFrame(meta)
    meta.to_csv(OUT3 / "relabel_meta.csv", index=False)
    lines = ["# Z2. Alert-group size and relabelling (exploratory)", "",
             "Arms: (a) X1 groups and labels; (b) a group is positive, and a hazard credited, only through its top term; (c) groups of 50 or more terms split into single-alert units with recomputed features. Forward GB with the X1 settings; Holm over the 9 sign tests. Feature-formula check on 200 one-term groups: largest absolute difference %.3g." % max_diff, "",
             "| Arm | Units | Positives | First model year | Forward AP |", "|---|---|---|---|---|"]
    for _, r in meta.iterrows():
        lines.append("| %s | %d | %d | %d | %.3f |" % (r.arm, r.units, r.positives, r.first_model_year, r.ap))
    lines += ["", "| Arm | Ranking | K | Units per year | Terms per year | Median terms | Max terms | Flagged | 12+ | Flagged hazards |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in res.iterrows():
        lines.append("| %s | %s | %d | %.1f | %.1f | %.0f | %d | %d | %d | %s |" % (r.arm, r.ranking, r.K, r.units_per_year, r.terms_per_year,
                                                                         r.median_terms, r.max_terms, r.flagged, r.m12, r.flagged_hazards))
    lines += ["", "| Arm | K | GB | p value | GB only | p only | p | min p | Holm p |", "|---|---|---|---|---|---|---|---|---|"]
    for _, r in tests.iterrows():
        lines.append("| %s | %d | %d | %d | %s | %s | %.3f | %.3f | %.3f |" % (r.arm, r.K, r.gb, r.p_value, r.gb_only or "none",
                                                                         r.p_only or "none", r.p, r.p_min, r.p_holm))
    (OUT3 / "relabel.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
