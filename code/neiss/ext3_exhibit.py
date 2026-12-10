"""Z4: the first alert group matched to melatonin (H12), as a reader would have seen it (addendum 3).

Writes analysis/ext3/melatonin_alert.md: the group's terms and counts, the case mix of the recent cases containing
MELATONIN, and the three earliest narratives in the 12-month window that contain MELATONIN, as in the public file.
The paper shows them shortened and paraphrased.

Usage: python ext3_exhibit.py
"""
import json

import numpy as np
import pandas as pd
from scipy import sparse

from alert_features import ADMITTED
from ext2_common import COUNTS, OUT3, TABLE, load_groups, run_dir

TERM = "MELATONIN"


def main():
    OUT3.mkdir(parents=True, exist_ok=True)
    g = load_groups()
    grp = g[g["hazard_list"].apply(lambda xs: "H12" in xs)].sort_values("t").iloc[0]
    al = pd.read_csv(run_dir("E2-A1-D1-s0") / "alerts.csv")
    a = al[(al["month"] == grp["month"]) & (al["group"] == grp["group"])].sort_values("p")
    docs = pd.read_parquet(COUNTS / "docs.parquet")
    m = docs["m"].to_numpy()
    tab = pd.read_parquet(TABLE, columns=["date", "case", "age_years", "sex", "disposition", "product_1", "narrative"]).sort_values(
        ["date", "case"]).reset_index(drop=True)
    X = sparse.load_npz(COUNTS / "terms_X.npz").tocsc()
    col = {v: j for j, v in enumerate(json.loads((COUNTS / "terms_vocab.json").read_text()))}
    t = int(grp["t"])
    lo = np.searchsorted(m, t - 11, side="left")
    hi = np.searchsorted(m, t, side="right")
    j = col[TERM]
    idx = X.indices[X.indptr[j]:X.indptr[j + 1]]
    idx = np.sort(idx[(idx >= lo) & (idx < hi)])
    sub = tab.iloc[idx]
    lines = ["# Z4. First alert group matched to melatonin (H12)", "",
             "Month %s, alert group %d, %d terms, top term %s (dated %s). Reference date of H12: 2019-09-01." % (
                 grp["month"], grp["group"], len(a), grp["top_term"], grp["alert_date"].date()), "",
             "| Term | Recent cases | Baseline cases | Rate ratio | p | Hospitals | Matched hazard |", "|---|---|---|---|---|---|---|"]
    for _, r in a.iterrows():
        lines.append("| %s | %d | %d | %.2f | %.2g | %d | %s |" % (r.unit, r.recent, r.base, r.rr, r.p, r.n_psu, r.hazards if isinstance(r.hazards, str) else ""))
    lines += ["", "Recent cases containing %s (12 months to %s): %d; median age %.1f years; under 5 years %.1f%%; admitted or transferred %.1f%%; commonest product code %s." % (
        TERM, grp["month"], len(sub), sub["age_years"].median(), 100 * (sub["age_years"] < 5).mean(),
        100 * sub["disposition"].astype(str).isin(ADMITTED).mean(), sub["product_1"].astype(str).value_counts().index[0]), "",
              "## The three earliest narratives in the window containing %s (public NEISS file, unedited)" % TERM, ""]
    for _, r in sub.head(3).iterrows():
        lines.append("- %s, age %.0f: %s" % (pd.Timestamp(r["date"]).strftime("%Y-%m"), r["age_years"], r["narrative"]))
    (OUT3 / "melatonin_alert.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
