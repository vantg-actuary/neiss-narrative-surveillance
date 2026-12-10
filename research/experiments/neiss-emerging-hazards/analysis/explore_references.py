"""EXPLORATORY: rescore the planned A1 and A2 alerts against two alternative reference dates per hazard.

Not in the frozen plan; written 2026-10-12 after the planned results were known. The primary reference is the
earliest document of any kind. Here the same alerts are scored against (a) the first regulatory document
(recall or Federal Register) and (b) the first PubMed title, taken from the columns first_regulatory and
first_publication of reference_dates.csv, for the hazards that have one. Nothing is selected.

Usage: python explore_references.py <experiment_dir> <reference_dates.csv>
"""
import sys
from pathlib import Path

import pandas as pd

E = Path(sys.argv[1])
refs = pd.read_csv(sys.argv[2], parse_dates=["reference_date", "first_regulatory", "first_publication"])
refs = refs[refs["set"] == "confirmatory"]
lines = ["# Exploratory: the planned alerts scored against alternative reference dates", "",
         "Not part of the frozen plan. Same alerts as the planned runs E2-A1-D1-s0 and E2-A2-D1-s0.", "",
         "| Reference date | Arm | Hazards with such a date | Flagged before | Flagged 12+ months before |", "|---|---|---|---|---|"]
for col, label in (("reference_date", "earliest document (planned)"), ("first_regulatory", "first recall or Federal Register document"),
                   ("first_publication", "first PubMed title")):
    for run, arm in (("E2-A1-D1-s0", "A1 terms"), ("E2-A2-D1-s0", "A2 product codes")):
        al = pd.read_csv(sorted((E / "runs" / run).glob("a*"))[-1] / "alerts.csv", parse_dates=["alert_date"])
        sub = refs[refs[col].notna()]
        before = m12 = 0
        for _, r in sub.iterrows():
            mine = al[al["hazards"].fillna("").str.split(";").apply(lambda xs: r["hazard"] in xs)]
            if len(mine):
                lead = (r[col] - mine["alert_date"].min()).days / 30.44
                before += lead > 0
                m12 += lead >= 12
        lines.append("| %s | %s | %d | %d | %d |" % (label, arm, len(sub), before, m12))
(E / "analysis" / "explore_references.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
