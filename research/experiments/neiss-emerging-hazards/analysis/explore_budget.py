"""EXPLORATORY: how many hazards are still flagged early when a reviewer reads only K alert groups a month?

Not in the frozen plan. Written on 2026-10-12 after the planned results were known, and fixed before this
script was first run: two ranking scores, seven budgets, every combination reported, none selected.
  score "p":    alert groups in a month ordered by their smallest p value (ties: larger recent count first)
  score "psu":  alert groups in a month ordered by the largest number of hospitals among their terms
A hazard counts as flagged early when a kept group contains a term alert matched to it, dated before the
reference date. Reads the alerts of the planned run E2-A1-D1-s0 and writes explore_budget.csv / .md.

Usage: python explore_budget.py <experiment_dir> <reference_dates.csv>
"""
import sys
from pathlib import Path

import pandas as pd

BUDGETS = [1, 2, 3, 5, 10, 20, 50]


def main(exp_dir, ref_file):
    E = Path(exp_dir)
    al = pd.read_csv(sorted((E / "runs" / "E2-A1-D1-s0").glob("a*"))[-1] / "alerts.csv", parse_dates=["alert_date"])
    refs = pd.read_csv(ref_file, parse_dates=["reference_date"])
    refs = refs[refs["set"] == "confirmatory"]
    n_months = al["month"].nunique()
    years = (al["t"].max() - al["t"].min() + 1) / 12.0
    g = al.groupby(["month", "group"]).agg(p=("p", "min"), recent=("recent", "max"), psu=("n_psu", "max"),
                                           date=("alert_date", "first"),
                                           hazards=("hazards", lambda s: ";".join(x for x in s.dropna() if x)))
    g = g.reset_index()
    rows = []
    for score in ("p", "psu"):
        if score == "p":
            ranked = g.sort_values(["month", "p", "recent"], ascending=[True, True, False])
        else:
            ranked = g.sort_values(["month", "psu", "recent"], ascending=[True, False, False])
        ranked["rank"] = ranked.groupby("month").cumcount() + 1
        for k in BUDGETS:
            kept = ranked[ranked["rank"] <= k]
            before = m12 = 0
            for _, r in refs.iterrows():
                mine = kept[kept["hazards"].str.split(";").apply(lambda xs: r["hazard"] in xs)]
                if len(mine):
                    lead = (r["reference_date"] - mine["date"].min()).days / 30.44
                    before += lead > 0
                    m12 += lead >= 12
            rows.append({"score": score, "groups_per_month": k, "groups_per_year": round(len(kept) / years, 1),
                         "flagged_before": int(before), "flagged_12m": int(m12), "hazards": len(refs)})
    out = pd.DataFrame(rows)
    out.to_csv(E / "analysis" / "explore_budget.csv", index=False)
    lines = ["# Exploratory: hazards flagged early under a monthly review budget", "",
             "Not part of the frozen plan; computed after the planned results were known. %d months, %d alert groups in total."
             % (n_months, len(g)), "",
             "| Ranking | Groups read per month | Groups per year | Flagged before reference (of %d) | Flagged 12+ months before |" % len(refs),
             "|---|---|---|---|---|"]
    for r in rows:
        lines.append("| %s | %d | %.1f | %d | %d |" % (
            "smallest p value" if r["score"] == "p" else "most hospitals", r["groups_per_month"], r["groups_per_year"],
            r["flagged_before"], r["flagged_12m"]))
    (E / "analysis" / "explore_budget.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
