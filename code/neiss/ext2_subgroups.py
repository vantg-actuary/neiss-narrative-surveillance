"""Y6 (a): detection and lead by clinical hazard class and by the age band of each hazard's cases.

Classes are fixed in the extension protocol (addendum 2), from the product, not from results.
Arms: term burst detector, product codes, naive term ratio (planned runs), GB forward and p-value ranking at K = 2.
If the age-stratified replays (Y6 b, ext2_age_runs) exist, they are summarised here too.

Usage: python ext2_subgroups.py
"""
import pandas as pd
from scipy.stats import fisher_exact

from ext2_common import EXT, OUT, clopper_pearson, load_groups, load_refs, per_hazard, per_hazard_from_run, summarise, topk

CLASSES = {"ingestion and poisoning": ["H01", "H02", "H05", "H10", "H11", "H12", "H15"],
           "ride-on and fall": ["H03", "H06", "H07", "H09", "H17", "H19"],
           "other": ["H04", "H14", "H18", "H20"]}


def band(age):
    return "under 5" if age < 5 else ("5 to 12" if age < 13 else "13 to 17")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    refs = load_refs()
    g = load_groups()
    prof = pd.read_csv(EXT / "hazard_profiles.csv").set_index("hazard")
    arms = {"term burst detector": per_hazard_from_run("E2-A1-D1-s0"),
            "product codes": per_hazard_from_run("E2-A2-D1-s0"),
            "naive term ratio": per_hazard_from_run("E2-A3-D1-s0"),
            "GB forward, K=2": per_hazard(g[topk(g, g["forward_gbm"], 2)], refs),
            "p value, K=2": per_hazard(g[topk(g, g["neg_log10_p_min"], 2)], refs)}
    groupings = {"class": {h: c for c, hs in CLASSES.items() for h in hs},
                 "age band of cases": {h: band(prof.loc[h, "median_age_years"]) for h in prof.index}}
    rows = []
    for gname, mapping in groupings.items():
        for level in dict.fromkeys(mapping.values()):
            hs = [h for h, v in mapping.items() if v == level]
            for arm, ph in arms.items():
                s = summarise(ph.loc[hs])
                lo, hi = clopper_pearson(s["flagged"], s["n"])
                rows.append({"grouping": gname, "level": level, "hazards": ",".join(hs), "n": s["n"], "arm": arm,
                             "flagged": s["flagged"], "flagged_lo": round(lo, 2), "flagged_hi": round(hi, 2), "m12": s["m12"],
                             "median_lead": s["median_lead"],
                             "median_lead_all_alerting": round(float(ph.loc[hs, "lead"].dropna().median()), 1) if ph.loc[hs, "lead"].notna().any() else None,
                             "alerting_any_time": int(ph.loc[hs, "lead"].notna().sum()),
                             "median_cases": float(prof.loc[hs, "cases"].median()),
                             "median_pct_admitted": float(prof.loc[hs, "pct_admitted"].median())})
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "subgroups.csv", index=False)
    t = arms["term burst detector"]
    ing, ride = CLASSES["ingestion and poisoning"], CLASSES["ride-on and fall"]
    a, b = int(t.loc[ing, "flagged"].sum()), int(t.loc[ride, "flagged"].sum())
    odds, p = fisher_exact([[a, len(ing) - a], [b, len(ride) - b]])
    lines = ["# Y6 (a). Detection and lead by clinical class and by age band (exploratory)", "",
             "Classes fixed in extension_protocol.md, addendum 2. Age band from the median age of each hazard's matching cases (`analysis/ext/hazard_profiles.csv`). Lead in months; median among hazards flagged before reference, and among all hazards with any alert. File: `subgroups.csv`.", "",
             "| Grouping | Level | Hazards | Arm | Flagged (95% CI) | 12+ | Median lead, flagged | Median lead, any alert | Alerting at any time |",
             "|---|---|---|---|---|---|---|---|---|"]
    for _, r in res.iterrows():
        lines.append("| %s | %s | %d | %s | %d (%.2f to %.2f) | %d | %s | %s | %d |" % (
            r.grouping, r.level, r.n, r.arm, r.flagged, r.flagged_lo, r.flagged_hi, r.m12, r.median_lead,
            r.median_lead_all_alerting, r.alerting_any_time))
    lines += ["", "Term burst detector, ingestion vs ride-on, flagged before reference: %d of %d against %d of %d; Fisher's exact test p = %.3f (descriptive, no correction)." % (
        a, len(ing), b, len(ride), p), ""]
    lines += ["Per-hazard leads of the term burst detector by class:", ""]
    for c, hs in CLASSES.items():
        lines.append("- %s: %s" % (c, "; ".join("%s %s" % (h, "no alert" if pd.isna(t.loc[h, "lead"]) else "%+.1f" % t.loc[h, "lead"]) for h in hs)))
    (OUT / "subgroups.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
