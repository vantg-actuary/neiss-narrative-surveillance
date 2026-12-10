"""W1 and W2: descriptive audits asked for by the TAIMMA 2027 reviewers (camera-ready, 2026-12-10).

W1 (reviewer 4, point 6): reading workload in more units than alert groups. For the p-value ranking and the forward
gradient-boosting ranking at K = 1, 2 and 5 groups per month, and for every group: groups, terms and narratives per
year. Narratives are counted two ways, both from alert_groups.parquet: `n_cases_top`, the recent (12-month) cases
containing the group's top term, which is what a reader opens to judge the group; and `recent_sum`, the recent cases
summed over all terms of the group, an upper bound on the distinct narratives (a case containing two terms of the
group is counted twice). No review time is estimated: nobody read the alerts, so there is no time to report.

W2 (reviewer 3): what the reader of one group a month under the forward GB ranking (2002-2024, the years the model
exists) actually read: share of the groups that match a listed hazard, and the unmatched groups of at most 2 terms
with the highest score (the small, focused groups; the 10 highest-scored unmatched groups overall are the generic
mega-groups of ext2_unmatched.py). No claim is made that any unmatched group is a real hazard; no narrative is shown.

Descriptive only, no test. Usage: python ext4_camera_ready.py   (writes analysis/ext4/)
"""
import pandas as pd

from ext2_common import EXP, load_groups, topk

OUT4 = EXP / "analysis" / "ext4"
YEARS = 301 / 12.0                       # evaluated months, 1999-12 to 2024-12, as in ext3_audit.py
FIRST_MODEL_YEAR = 2002


def main():
    OUT4.mkdir(parents=True, exist_ok=True)
    g = load_groups()

    rows = [{"reading": "every group", "K": None, "groups_per_year": len(g) / YEARS,
             "terms_per_year": g["n_terms"].sum() / YEARS, "top_term_narratives_per_year": g["n_cases_top"].sum() / YEARS,
             "all_term_narratives_per_year_upper": g["recent_sum"].sum() / YEARS}]
    for name, col in (("p value", "neg_log10_p_min"), ("GB forward", "forward_gbm")):
        for k in (1, 2, 5):
            keep = topk(g, g[col], k)
            s = g.loc[keep]
            rows.append({"reading": name, "K": k, "groups_per_year": keep.sum() / YEARS,
                         "terms_per_year": s["n_terms"].sum() / YEARS,
                         "top_term_narratives_per_year": s["n_cases_top"].sum() / YEARS,
                         "all_term_narratives_per_year_upper": s["recent_sum"].sum() / YEARS})
    w1 = pd.DataFrame(rows)
    w1.to_csv(OUT4 / "workload_units.csv", index=False)

    keep = topk(g, g["forward_gbm"], 1)
    read = g.loc[keep & (g["year"] >= FIRST_MODEL_YEAR)].copy()
    read["matched"] = read["hazard_list"].apply(len) > 0
    small = read[(~read["matched"]) & (read["n_terms"] <= 2)].sort_values("forward_gbm", ascending=False).head(10)
    small = small[["month", "top_term", "n_terms", "n_cases_top", "base_max", "n_psu_max", "age_mean", "share_under5",
                   "share_admitted", "top_code", "forward_gbm"]]
    small.to_csv(OUT4 / "unmatched_small_read.csv", index=False)

    lines = ["# W1. Reading workload in groups, terms and narratives (descriptive)", "",
             "Narratives behind the top term: recent cases containing the group's top term. All terms (upper bound): "
             "recent cases summed over the group's terms, counting a case once per term it contains.", "",
             "| Reading | K | Groups per year | Terms per year | Narratives per year, top term | Narratives per year, all terms (upper bound) |",
             "|---|---|---|---|---|---|"]
    for _, r in w1.iterrows():
        lines.append("| %s | %s | %.1f | %.1f | %.1f | %.1f |" % (
            r.reading, "" if pd.isna(r.K) else int(r.K), r.groups_per_year, r.terms_per_year,
            r.top_term_narratives_per_year, r.all_term_narratives_per_year_upper))
    lines += ["", "# W2. What the reader of one group a month read (forward GB, %d-2024)" % FIRST_MODEL_YEAR, "",
              "Groups read: %d; matching a listed hazard (confirmatory, H08 or H13): %d (%.1f%%); of at most 2 terms: %d; "
              "unmatched with at most 2 terms: %d." % (
                  len(read), int(read["matched"].sum()), 100 * read["matched"].mean(), int((read["n_terms"] <= 2).sum()),
                  int(((~read["matched"]) & (read["n_terms"] <= 2)).sum())), "",
              "Unmatched groups of at most 2 terms with the highest score. No claim is made that any is a hazard.", "",
              "| Month | Top term | Terms | Recent cases | Baseline cases | Hospitals | Mean age | Under 5 | Admitted | Commonest code | Score |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in small.iterrows():
        lines.append("| %s | %s | %d | %d | %d | %d | %.1f | %.2f | %.2f | %s | %.3f |" % (
            r.month, r.top_term, r.n_terms, r.n_cases_top, r.base_max, r.n_psu_max, r.age_mean, r.share_under5,
            r.share_admitted, r.top_code, r.forward_gbm))
    (OUT4 / "camera_ready.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
