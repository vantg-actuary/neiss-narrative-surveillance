"""Y7: sensitivity of the main counts to the two doubtful detections (H02 MAGNETIC BALL 2005; H09 ELECTRIC SCOOTER 2001).

Variant A: H02 and H09 removed from the set (15 hazards).
Variant B: both counted as not flagged by any text arm (17 hazards; product codes unchanged).
Variant C: each arm's first matched alert for H02 and H09 discarded and its next matched alert used.

Usage: python ext2_doubtful.py
"""
import numpy as np
import pandas as pd

from ext2_common import (OUT, TEST_BUDGETS, clopper_pearson, load_groups, load_refs, names, run_dir, sign_test,
                         summarise, topk)

DOUBT = ["H02", "H09"]
RUNS = {"term burst detector": "E2-A1-D1-s0", "product codes": "E2-A2-D1-s0", "naive term ratio": "E2-A3-D1-s0"}
TEXT_ARMS = {"term burst detector", "naive term ratio", "GB forward", "p value"}


def from_alerts(alerts, refs, skip_first=()):
    """Per-hazard first matched alert from an alerts table, discarding the first one for hazards in skip_first."""
    al = alerts.copy()
    al["hl"] = al["hazards"].fillna("").apply(lambda s: [h for h in s.split(";") if h])
    rows = []
    for _, r in refs.iterrows():
        mine = al[al["hl"].apply(lambda xs: r["hazard"] in xs)].sort_values("alert_date")
        dates = mine["alert_date"].drop_duplicates().tolist()
        if r["hazard"] in skip_first:
            dates = dates[1:]
        first = dates[0] if dates else pd.NaT
        lead = (r["reference_date"] - first).days / 30.44 if pd.notna(first) else np.nan
        rows.append({"hazard": r["hazard"], "first_alert": first, "lead": lead,
                     "flagged": bool(pd.notna(lead) and lead > 0), "m12": bool(pd.notna(lead) and lead >= 12)})
    return pd.DataFrame(rows).set_index("hazard")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    refs = load_refs()
    g = load_groups()
    arms = {}
    for name, run in RUNS.items():
        al = pd.read_csv(run_dir(run) / "alerts.csv", parse_dates=["alert_date"])
        arms[name] = {"planned": from_alerts(al, refs), "C": from_alerts(al, refs, DOUBT)}
    for name, col in (("GB forward", "forward_gbm"), ("p value", "neg_log10_p_min")):
        for k in TEST_BUDGETS:
            kept = g[topk(g, g[col], k)].rename(columns={})
            kept = kept.assign(hazards=kept["hazards"].fillna(""))
            arms["%s K=%d" % (name, k)] = {"planned": from_alerts(kept, refs), "C": from_alerts(kept, refs, DOUBT)}

    rows, notes = [], []
    for arm, d in arms.items():
        base = d["planned"]
        text = arm.split(" K=")[0] in TEXT_ARMS
        variants = {"planned": base,
                    "A (H02, H09 removed)": base.drop(index=DOUBT),
                    "B (H02, H09 not flagged by text)": base.assign(
                        flagged=base["flagged"] & ~(base.index.isin(DOUBT) & text),
                        m12=base["m12"] & ~(base.index.isin(DOUBT) & text)),
                    "C (next matched alert)": d["C"]}
        for v, ph in variants.items():
            s = summarise(ph)
            lo, hi = clopper_pearson(s["flagged"], s["n"])
            lo12, hi12 = clopper_pearson(s["m12"], s["n"])
            rows.append({"arm": arm, "variant": v, "n_hazards": s["n"], "flagged": s["flagged"], "flagged_lo": lo, "flagged_hi": hi,
                         "m12": s["m12"], "m12_lo": lo12, "m12_hi": hi12, "median_lead": s["median_lead"]})
        for h in DOUBT:
            notes.append({"arm": arm, "hazard": h, "planned_first": base.loc[h, "first_alert"], "planned_lead": base.loc[h, "lead"],
                          "next_first": d["C"].loc[h, "first_alert"], "next_lead": d["C"].loc[h, "lead"]})
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "doubtful_sensitivity.csv", index=False)
    nt = pd.DataFrame(notes)
    nt.to_csv(OUT / "doubtful_next_alerts.csv", index=False)

    # R2 sign test (terms vs codes) under each variant
    r2 = []
    for v in ("planned", "A (H02, H09 removed)", "B (H02, H09 not flagged by text)", "C (next matched alert)"):
        def get(arm):
            base = arms[arm]["planned"]
            if v.startswith("A"):
                return base.drop(index=DOUBT)["flagged"]
            if v.startswith("B"):
                return (base["flagged"] & ~(base.index.isin(DOUBT) & (arm in TEXT_ARMS)))
            if v.startswith("C"):
                return arms[arm]["C"]["flagged"]
            return base["flagged"]
        a, b = get("term burst detector"), get("product codes")
        b = b.reindex(a.index)
        n10, n01, p, pmin = sign_test(a, b)
        r2.append({"variant": v, "n_hazards": len(a), "terms": int(a.sum()), "codes": int(b.sum()), "terms_only": n10,
                   "codes_only": n01, "terms_only_hazards": names(a.index[a & ~b]), "codes_only_hazards": names(a.index[~a & b]),
                   "p_sign": p, "p_min": pmin})
    r2 = pd.DataFrame(r2)
    r2.to_csv(OUT / "doubtful_r2.csv", index=False)

    lines = ["# Y7. Sensitivity of the main counts to the two doubtful detections (exploratory)", "",
             "Doubtful first alerts: H02 (magnet sets) on MAGNETIC BALL, 2005-06; H09 (electric scooters) on ELECTRIC SCOOTER, 2001-12. Files: `doubtful_sensitivity.csv`, `doubtful_next_alerts.csv`, `doubtful_r2.csv`.", "",
             "| Arm | Variant | Hazards | Flagged (95% CI) | 12+ (95% CI) | Median lead |", "|---|---|---|---|---|---|"]
    for _, r in res.iterrows():
        lines.append("| %s | %s | %d | %d (%.2f to %.2f) | %d (%.2f to %.2f) | %s |" % (
            r.arm, r.variant, r.n_hazards, r.flagged, r.flagged_lo, r.flagged_hi, r.m12, r.m12_lo, r.m12_hi, r.median_lead))
    lines += ["", "## Next matched alert after the doubtful one", "", "| Arm | Hazard | First alert | Lead | Next alert | Lead |", "|---|---|---|---|---|---|"]
    for _, r in nt.iterrows():
        f = lambda x: "" if pd.isna(x) else (x.strftime("%Y-%m") if hasattr(x, "strftime") else "%.1f" % x)
        lines.append("| %s | %s | %s | %s | %s | %s |" % (r.arm, r.hazard, f(r.planned_first), f(r.planned_lead), f(r.next_first), f(r.next_lead)))
    lines += ["", "## Rule R2 (terms vs product codes) under each variant", "",
              "| Variant | Hazards | Terms | Codes | Terms only | Codes only | Sign-test p | Smallest attainable p |", "|---|---|---|---|---|---|---|---|"]
    for _, r in r2.iterrows():
        lines.append("| %s | %d | %d | %d | %d (%s) | %d (%s) | %.3f | %.3f |" % (
            r.variant, r.n_hazards, r.terms, r.codes, r.terms_only, r.terms_only_hazards, r.codes_only, r.codes_only_hazards, r.p_sign, r.p_min))
    (OUT / "doubtful.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
