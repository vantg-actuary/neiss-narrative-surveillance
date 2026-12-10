"""Matched cases per hazard and calendar year (descriptive), for Fig. 1 of the paper.

Usage: python ext2_hazard_years.py   (writes analysis/ext2/hazard_cases_by_year.csv)
"""
import json

import pandas as pd
from scipy import sparse

from ext2_common import COUNTS, OUT, load_refs


def main():
    H = sparse.load_npz(COUNTS / "hazard_match.npz").tocsc()
    ids = json.loads((COUNTS / "hazard_ids.json").read_text())
    year = pd.read_parquet(COUNTS / "docs.parquet", columns=["year"])["year"].to_numpy()
    rows = []
    for h in load_refs()["hazard"]:
        idx = H[:, ids.index(h)].indices
        vc = pd.Series(year[idx]).value_counts()
        for y in range(1997, 2025):
            rows.append({"hazard": h, "year": y, "cases": int(vc.get(y, 0))})
    pd.DataFrame(rows).to_csv(OUT / "hazard_cases_by_year.csv", index=False)
    print(pd.DataFrame(rows).groupby("hazard")["cases"].sum())


if __name__ == "__main__":
    main()
