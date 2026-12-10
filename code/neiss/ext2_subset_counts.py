"""Y6 (b) and Y9: write a copy of the count files restricted to a subset of cases, for run_detector.py.

The vocabulary, the hazard expressions and the months are unchanged; only rows (cases) are removed.
Subsets:
  age_u5      cases under 5 years
  age_5_12    cases 5 to 12 years
  age_13_17   cases 13 to 17 years
  panel       cases from hospitals (PSU) that report cases in every year 1997-2024

Usage: python ext2_subset_counts.py <subset> <out_counts_dir>
"""
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

from ext2_common import COUNTS, TABLE


def main(subset, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    docs = pd.read_parquet(COUNTS / "docs.parquet")
    if subset.startswith("age"):
        tab = pd.read_parquet(TABLE, columns=["date", "case", "age_years"]).sort_values(["date", "case"]).reset_index(drop=True)
        assert (tab["case"].to_numpy() == docs["case"].to_numpy()).all()
        age = tab["age_years"].to_numpy(float)
        keep = {"age_u5": age < 5, "age_5_12": (age >= 5) & (age < 13), "age_13_17": age >= 13}[subset]
    elif subset == "panel":
        years = docs.groupby("psu")["year"].nunique()
        full = set(years[years == docs["year"].nunique()].index)
        keep = docs["psu"].isin(full).to_numpy()
        print("hospitals in every year: %d of %d" % (len(full), len(years)))
    else:
        raise SystemExit("unknown subset " + subset)
    rows = np.flatnonzero(keep)
    docs.iloc[rows].reset_index(drop=True).to_parquet(out / "docs.parquet", index=False)
    for name in ("terms_X.npz", "codes_X.npz", "hazard_match.npz"):
        M = sparse.load_npz(COUNTS / name).tocsr()
        sparse.save_npz(out / name, M[rows])
    for name in ("months.json", "terms_vocab.json", "codes_vocab.json", "hazard_ids.json"):
        shutil.copy(COUNTS / name, out / name)
    print("%s: %d of %d cases (%.1f%%)" % (subset, len(rows), len(docs), 100 * len(rows) / len(docs)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
