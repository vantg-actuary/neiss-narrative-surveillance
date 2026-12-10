"""Y8: the 10 unmatched alert groups with the highest forward gradient-boosting score (transparency table).

No claim is made that any of these is a real hazard. No narrative text is written out.
Columns: top term, month, recent cases of the top term, hospitals, median age, share admitted or transferred,
commonest product code (with its NEISS product title when the code list is available in the data folder).

Usage: python ext2_unmatched.py
"""
import json

import numpy as np
import pandas as pd
from scipy import sparse

from ext2_common import COUNTS, OUT, TABLE, load_groups

RECENT = 12
ADMITTED = {"2", "4", "5", "8"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    g = load_groups()
    first_model_year = 2002
    cand = g[(g["hazard_list"].apply(len) == 0) & (g["year"] >= first_model_year)]
    top = cand.sort_values("forward_gbm", ascending=False).head(10).copy()

    docs = pd.read_parquet(COUNTS / "docs.parquet")
    m = docs["m"].to_numpy()
    tab = pd.read_parquet(TABLE, columns=["date", "case", "age_years", "disposition", "product_1"]).sort_values(
        ["date", "case"]).reset_index(drop=True)
    assert (tab["case"].to_numpy() == docs["case"].to_numpy()).all()
    age = tab["age_years"].to_numpy(float)
    adm = tab["disposition"].astype(str).isin(ADMITTED).to_numpy()
    code = tab["product_1"].astype(str).to_numpy()
    X = sparse.load_npz(COUNTS / "terms_X.npz").tocsc()
    col = {v: j for j, v in enumerate(json.loads((COUNTS / "terms_vocab.json").read_text()))}
    n_months = int(m.max()) + 1
    starts = np.searchsorted(m, np.arange(n_months), side="left")
    ends = np.searchsorted(m, np.arange(n_months), side="right")
    rows = []
    for _, r in top.iterrows():
        t = int(r["t"])
        j = col[r["top_term"]]
        idx = X.indices[X.indptr[j]:X.indptr[j + 1]]
        idx = idx[(idx >= starts[t - RECENT + 1]) & (idx < ends[t])]
        vc = pd.Series(code[idx]).value_counts()
        rows.append({"top_term": r["top_term"], "month": r["month"], "terms_in_group": int(r["n_terms"]),
                     "recent_cases": int(len(idx)), "baseline_cases": int(r["base_max"]), "hospitals": int(r["n_psu_max"]),
                     "median_age": float(np.nanmedian(age[idx])), "pct_admitted": round(100 * float(adm[idx].mean()), 1),
                     "top_product_code": str(vc.index[0]), "top_code_share": round(float(vc.iloc[0] / vc.sum()), 2),
                     "gb_forward_score": round(float(r["forward_gbm"]), 3),
                     "rank_in_month": int((g.loc[g["month"] == r["month"], "forward_gbm"] > r["forward_gbm"]).sum() + 1)})
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "unmatched_top10.csv", index=False)
    lines = ["# Y8. The 10 unmatched alert groups with the highest forward GB score (2002-2024)", "",
             "Shown for transparency: what a reviewer would have read. No claim is made that any is a real hazard. File: `unmatched_top10.csv`.", "",
             "| Top term | Month | Terms in group | Recent cases | Baseline cases | Hospitals | Median age | Admitted % | Commonest product code (share) | Score | Rank in month |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in res.iterrows():
        lines.append("| %s | %s | %d | %d | %d | %d | %.1f | %.1f | %s (%.2f) | %.3f | %d |" % (
            r.top_term, r.month, r.terms_in_group, r.recent_cases, r.baseline_cases, r.hospitals, r.median_age,
            r.pct_admitted, r.top_product_code, r.top_code_share, r.gb_forward_score, r.rank_in_month))
    (OUT / "unmatched_top10.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
