"""Apply the frozen plan's decision rules that the analysis tool cannot express.

The plan's unit is the hazard and each arm has one deterministic run, so the tool's seed-based designs give
"undetermined" for the absolute rules of C0, C1, C3 and C4. This script computes exactly what the Analysis plan
of plan.md names (exact binomial intervals over hazards, the exact sign test for C2, burden ratios for C3) from
the run files, applies each rule as written in claims.csv, and writes plan_rules.md.

Usage: python plan_rules.py <experiment_dir>
"""
import json
import sys
from pathlib import Path

import pandas as pd
from scipy.stats import beta, binomtest


def cp(k, n, level=0.95):
    """Clopper-Pearson interval for k successes of n."""
    a = 1 - level
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return lo, hi


def main(exp_dir):
    E = Path(exp_dir)

    def run(name):
        folder = sorted((E / "runs" / name).glob("a*"))[-1]
        return json.loads((folder / "summary.json").read_text()), pd.read_csv(folder / "hazards_scored.csv").set_index("hazard")

    out = ["# Plan rules applied outside the analysis tool", "",
           "Computed by `analysis/plan_rules.py` from each run's `summary.json` and `hazards_scored.csv` (last attempt).",
           "Intervals are exact binomial (Clopper-Pearson) 95% intervals over hazards, as the Analysis plan names.", ""]

    s0, h0 = run("E1-A1-D0-s0")
    v = "supports" if s0["n_detected_before"] == 1 else ("counts against" if s0["n_detected_any"] == 0 else "inconclusive")
    out += ["## C0", "H08 detected_before = %d, detected_any = %d. Rule outcome: **%s**." % (
        s0["n_detected_before"], s0["n_detected_any"], v), ""]

    s1, h1 = run("E2-A1-D1-s0")
    n = s1["n_hazards"]
    k12, kb, burden = s1["n_detected_12m"], s1["n_detected_before"], s1["alert_groups_per_year"]
    lo, hi = cp(k12, n)
    if k12 / n >= 0.50 and burden <= 10:
        v = "supports"
    elif kb < 3 or burden > 50:
        v = "counts against"
    else:
        v = "inconclusive"
    out += ["## C1", "recall_12m = %d of %d = %.4f, 95%% interval [%.4f, %.4f]; hazards detected before reference = %d; "
            "alert groups per year = %.1f." % (k12, n, k12 / n, lo, hi, kb, burden),
            "Rule: recall_12m >= 0.50 with burden <= 10 supports; fewer than 3 detected before reference or burden > 50 counts against.",
            "Rule outcome: **%s** (%s)." % (v, "burden above 50" if burden > 50 else "see numbers"), ""]

    s2, h2 = run("E2-A2-D1-s0")
    b = int((h1["detected_before"] & ~h2["detected_before"]).sum())
    c = int((~h1["detected_before"] & h2["detected_before"]).sum())
    diff = int(h1["detected_before"].sum()) - int(h2["detected_before"].sum())
    p = binomtest(b, b + c).pvalue if b + c else 1.0
    v = "supports" if (diff >= 4 and p <= 0.025) else ("counts against" if diff <= 0 else "inconclusive")
    out += ["## C2", "Detected before reference: A1 %d, A2 %d, difference %d hazards; discordant hazards %d (A1 only) and %d (A2 only); "
            "exact two-sided sign test p = %.4f." % (int(h1["detected_before"].sum()), int(h2["detected_before"].sum()), diff, b, c, p),
            "Rule: difference >= 4 with p <= 0.025 supports; difference <= 0 counts against.",
            "Rule outcome: **%s**." % v, ""]

    out += ["## C3"]
    parts = []
    for arm, label in (("E3-A5-D1-s0", "A5 no multiplicity control"), ("E3-A6-D1-s0", "A6 no hospital rule")):
        s, h = run(arm)
        ratio = s["alert_groups_per_year"] / burden
        lost = s["n_detected_before"] - kb
        if ratio >= 2 and lost <= 1:
            vv = "supports"
        elif ratio < 1.2:
            vv = "counts against"
        else:
            vv = "inconclusive"
        parts.append(vv)
        out += ["%s: burden %.1f, ratio to A1 %.2f; detected before reference %d against %d for A1 (A1 loses %d). Component outcome: %s." % (
            label, s["alert_groups_per_year"], ratio, s["n_detected_before"], kb, lost, vv)]
    v = "supports" if "supports" in parts else ("counts against" if all(x == "counts against" for x in parts) else "inconclusive")
    out += ["Rule: A5 or A6 burden at least 2 times A1 with A1 losing at most 1 hazard supports; ratio below 1.2 counts against.",
            "Rule outcome: **%s** (one component inconclusive, one counts against, none supports)." % v
            if v == "inconclusive" else "Rule outcome: **%s**." % v, ""]

    s4, h4 = run("E4-A1-D2-s0")
    k = s4["n_detected_before"]
    lo, hi = cp(k, s4["n_hazards"])
    v = "supports" if k / s4["n_hazards"] >= 0.25 else ("counts against" if k < 2 else "inconclusive")
    out += ["## C4", "recall_before with alerts dated at public release = %d of %d = %.4f, 95%% interval [%.4f, %.4f]." % (
        k, s4["n_hazards"], k / s4["n_hazards"], lo, hi),
        "Rule: recall_before >= 0.25 supports; fewer than 2 hazards counts against.", "Rule outcome: **%s**." % v, ""]

    lo, hi = cp(kb, n)
    out += ["## Other figures used in the report",
            "A1 recall_before = %d of %d = %.4f, 95%% interval [%.4f, %.4f]." % (kb, n, kb / n, lo, hi),
            "A1 median lead among hazards detected before reference = %.1f months." % s1["median_lead_months"],
            "A1 alerts (terms) per year = %.1f; alert groups per year = %.1f; evaluated months %s to %s." % (
                s1["alerts_per_year"], burden, s1["first_evaluated_month"], s1["last_month"])]
    s3, _ = run("E2-A3-D1-s0")
    out += ["A3 naive ratio: detected before reference %d, 12+ months before %d, alert groups per year %.1f." % (
        s3["n_detected_before"], s3["n_detected_12m"], s3["alert_groups_per_year"]),
        "A2 product codes: detected before reference %d, 12+ months before %d, alert groups per year %.1f." % (
        s2["n_detected_before"], s2["n_detected_12m"], s2["alert_groups_per_year"])]
    (E / "analysis" / "plan_rules.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
