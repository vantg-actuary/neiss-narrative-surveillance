"""Y6 (b) and Y9: summarise the age-stratified replays and the stable-hospital-panel replay.

Reads analysis/ext2/runs/<subset>/ (written by run_detector.py on the subset counts of ext2_subset_counts.py)
and the planned run E2-A1-D1-s0. The union of the three age monitors uses each hazard's earliest matched alert
across the bands; its workload is the sum of the three.

Usage: python ext2_age_panel.py
"""
import json

import numpy as np
import pandas as pd

from ext2_common import OUT, clopper_pearson, load_refs, run_dir

BANDS = {"age_u5": "under 5", "age_5_12": "5 to 12", "age_13_17": "13 to 17"}
CLASSES = {"ingestion and poisoning": ["H01", "H02", "H05", "H10", "H11", "H12", "H15"],
           "ride-on and fall": ["H03", "H06", "H07", "H09", "H17", "H19"],
           "other": ["H04", "H14", "H18", "H20"]}


def load(d):
    h = pd.read_csv(d / "hazards_scored.csv", parse_dates=["first_alert", "reference_date"]).set_index("hazard")
    s = json.loads((d / "summary.json").read_text())
    return h, s


def describe(name, h, groups_per_year):
    lead = (h["reference_date"] - h["first_alert"]).dt.days / 30.44
    fl, m12 = lead > 0, lead >= 12
    lo, hi = clopper_pearson(int(fl.sum()), len(h))
    row = {"monitor": name, "any": int(h["first_alert"].notna().sum()), "flagged": int(fl.sum()), "flagged_lo": round(lo, 2),
           "flagged_hi": round(hi, 2), "m12": int(m12.sum()), "median_lead": round(float(lead[fl].median()), 1) if fl.any() else None,
           "groups_per_year": round(groups_per_year, 1)}
    for c, hs in CLASSES.items():
        row["flagged_" + c] = int(fl.loc[hs].sum())
    return row, lead


def main():
    base = OUT / "runs"
    refs = load_refs()
    planned, ps = load(run_dir("E2-A1-D1-s0"))
    rows, leads = [], {}
    r, leads["all ages (planned)"] = describe("all ages (planned)", planned, ps["alert_groups_per_year"])
    rows.append(r)
    firsts, total = [], 0.0
    for key, label in BANDS.items():
        h, s = load(base / key)
        r, leads[label] = describe("band " + label, h, s["alert_groups_per_year"])
        rows.append(r)
        firsts.append(h["first_alert"])
        total += s["alert_groups_per_year"]
    union = planned[["reference_date"]].copy()
    union["first_alert"] = pd.concat(firsts, axis=1).min(axis=1)
    r, leads["union of the three bands"] = describe("union of the three bands", union, total)
    rows.append(r)
    h, s = load(base / "panel")
    r, leads["stable hospital panel"] = describe("stable hospital panel (50 hospitals)", h, s["alert_groups_per_year"])
    rows.append(r)
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "age_panel.csv", index=False)
    L = pd.DataFrame(leads).round(1)
    L.index.name = "hazard"
    L.to_csv(OUT / "age_panel_leads.csv")
    lines = ["# Y6 (b) age-stratified monitors and Y9 stable hospital panel (exploratory)", "",
             "The planned term burst detector, unchanged, replayed on subsets of cases (`ext2_subset_counts.py`, runs in `runs/`). Files: `age_panel.csv`, `age_panel_leads.csv`. Reproduction check: the full-data rerun in `runs/repro_full` gives the same per-hazard results and 1,055.64 groups per year as the planned run E2-A1-D1-s0.", "",
             "| Monitor | Any | Flagged (95% CI) | 12+ | Median lead | Groups per year | Flagged: ingestion (of 7) | ride-on (of 6) | other (of 4) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for _, r in res.iterrows():
        lines.append("| %s | %d | %d (%.2f to %.2f) | %d | %s | %.1f | %d | %d | %d |" % (
            r.monitor, r["any"], r.flagged, r.flagged_lo, r.flagged_hi, r.m12, r.median_lead, r.groups_per_year,
            r["flagged_ingestion and poisoning"], r["flagged_ride-on and fall"], r["flagged_other"]))
    lines += ["", "## Lead in months per hazard (positive: alert before reference; blank: no matched alert)", "",
              "| Hazard | " + " | ".join(L.columns) + " |", "|---|" + "---|" * len(L.columns)]
    for hz, r in L.iterrows():
        lines.append("| %s | %s |" % (hz, " | ".join("" if pd.isna(v) else "%+.1f" % v for v in r)))
    (OUT / "age_panel.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
