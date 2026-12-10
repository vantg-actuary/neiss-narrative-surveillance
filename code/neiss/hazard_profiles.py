"""Clinical profile of the cases matching each hazard (descriptive, extension X4).

For every confirmatory hazard: number of matching cases, median age, share under 5 years, share male,
share admitted or transferred, and the commonest diagnosis code. Unweighted NEISS cases under 18, 1997-2024.

Usage: python hazard_profiles.py <counts_dir> <table.parquet> <reference_dates.csv> <out.csv>
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

ADMITTED = {"2", "4", "5", "8"}   # NEISS disposition: transferred, admitted, held for observation, died


def main(counts_dir, table, ref_file, out_file):
    cdir = Path(counts_dir)
    H = sparse.load_npz(cdir / "hazard_match.npz").tocsc()
    ids = json.loads((cdir / "hazard_ids.json").read_text())
    docs = pd.read_parquet(cdir / "docs.parquet", columns=["case"])
    tab = pd.read_parquet(table, columns=["date", "case", "age_years", "sex", "disposition", "diagnosis"]).sort_values(
        ["date", "case"]).reset_index(drop=True)
    assert (tab["case"].to_numpy() == docs["case"].to_numpy()).all()
    refs = pd.read_csv(ref_file)
    refs = refs[refs["set"] == "confirmatory"]
    rows = []
    for _, r in refs.iterrows():
        idx = H[:, ids.index(r["hazard"])].indices
        t = tab.iloc[np.sort(idx)]
        rows.append({"hazard": r["hazard"], "name": r["name"], "cases": int(len(t)),
                     "median_age_years": round(float(t["age_years"].median()), 1) if len(t) else None,
                     "pct_under5": round(100 * float((t["age_years"] < 5).mean()), 1) if len(t) else None,
                     "pct_male": round(100 * float((t["sex"].astype(str) == "1").mean()), 1) if len(t) else None,
                     "pct_admitted": round(100 * float(t["disposition"].astype(str).isin(ADMITTED).mean()), 1) if len(t) else None,
                     "top_diagnosis_code": str(t["diagnosis"].astype(str).value_counts().index[0]) if len(t) else ""})
    all_adm = 100 * float(tab["disposition"].astype(str).isin(ADMITTED).mean())
    out = pd.DataFrame(rows)
    out.to_csv(out_file, index=False)
    print(out.to_string())
    print("all pediatric cases: %d; admitted or transferred %.1f%%; median age %.1f; under 5 %.1f%%" % (
        len(tab), all_adm, tab["age_years"].median(), 100 * (tab["age_years"] < 5).mean()))


if __name__ == "__main__":
    main(*sys.argv[1:5])
