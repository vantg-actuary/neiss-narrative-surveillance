"""Descriptive analyses of the planned term-detector alerts (extension X4). No model.

Usage: python ext_describe.py <run_dir> <ext_dir> <reference_dates.csv> <etl_report.csv> <out_dir>
"""
import sys
from pathlib import Path

import pandas as pd
from scipy.stats import spearmanr


def main(run_dir, ext_dir, ref_file, etl_report, out_dir):
    out = Path(out_dir)
    al = pd.read_csv(Path(run_dir) / "alerts.csv", parse_dates=["alert_date"])
    al["hazards"] = al["hazards"].fillna("")
    groups = pd.read_parquet(Path(ext_dir) / "alert_groups.parquet")
    refs = pd.read_csv(ref_file, parse_dates=["reference_date"])
    refs = refs[refs["set"] == "confirmatory"]

    rows = []
    for _, r in refs.iterrows():
        mine = al[al["hazards"].str.split(";").apply(lambda xs: r["hazard"] in xs)]
        gm = groups[groups["hazards"].str.split(";").apply(lambda xs: r["hazard"] in xs)]
        rows.append({"hazard": r["hazard"], "name": r["name"], "alert_terms": int(len(mine)),
                     "distinct_terms": int(mine["unit"].nunique()), "alert_groups": int(len(gm)),
                     "alert_groups_before_reference": int((gm["alert_date"] < r["reference_date"]).sum()),
                     "months_with_an_alert": int(mine["month"].nunique())})
    frag = pd.DataFrame(rows)
    frag.to_csv(out / "fragmentation.csv", index=False)

    groups["year"] = groups["month"].str[:4].astype(int)
    comp = groups[groups["year"] >= 2000].groupby("year").agg(
        alert_groups=("group", "size"), all_terms_new=("share_terms_new", lambda s: int((s == 1).sum())),
        labelled_hazard=("label", "sum")).reset_index()
    comp["share_all_terms_new"] = comp["all_terms_new"] / comp["alert_groups"]
    etl = pd.read_csv(etl_report)[["year", "mean_narrative_chars_pediatric"]]
    comp = comp.merge(etl, on="year")
    comp.to_csv(out / "composition_by_year.csv", index=False)
    rho, p = spearmanr(comp["alert_groups"], comp["mean_narrative_chars_pediatric"])
    rho_new, p_new = spearmanr(comp["all_terms_new"], comp["mean_narrative_chars_pediatric"])

    lines = ["# Descriptive analyses of the planned term-detector alerts (exploratory)", "",
             "## Fragmentation: one hazard raises many alerts", "",
             "| Hazard | Alert terms | Distinct terms | Alert groups | Groups before reference | Months with an alert |",
             "|---|---|---|---|---|---|"]
    for r in frag.itertuples():
        lines.append("| %s %s | %d | %d | %d | %d | %d |" % (r.hazard, r.name, r.alert_terms, r.distinct_terms,
                                                         r.alert_groups, r.alert_groups_before_reference, r.months_with_an_alert))
    lines += ["", "Total over the 17 hazards: %d alert terms in %d alert groups; median alert groups per hazard %.1f." % (
        frag["alert_terms"].sum(), frag["alert_groups"].sum(), frag["alert_groups"].median()), "",
        "## Composition and narrative length, 2000-2024", "",
        "Alert groups in total: %d; of these, %d (%.1f%%) consist only of terms never seen in the baseline window, and %d (%.2f%%) match a listed hazard." % (
            comp["alert_groups"].sum(), comp["all_terms_new"].sum(), 100 * comp["all_terms_new"].sum() / comp["alert_groups"].sum(),
            groups.loc[groups["year"] >= 2000, "label"].sum(), 100 * groups.loc[groups["year"] >= 2000, "label"].mean()),
        "Spearman correlation across the 25 calendar years between alert groups per year and mean narrative length: rho = %.3f (p = %.4f)." % (rho, p),
        "The same for alert groups made only of new terms: rho = %.3f (p = %.4f)." % (rho_new, p_new)]
    (out / "describe.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:6])
