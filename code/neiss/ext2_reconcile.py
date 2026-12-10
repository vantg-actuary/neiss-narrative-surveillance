"""Y0: reconcile the alert-group counts quoted in the paper, and describe feature directions (descriptive).

Usage: python ext2_reconcile.py     (writes analysis/ext2/reconcile.md and feature_medians.csv)
"""
import pandas as pd

from ext2_common import OUT, load_groups, load_refs

FEATS = ["months_since_first_seen", "n_terms", "log_rr_max", "n_psu_max", "code_entropy", "code_top_share",
         "age_mean", "neg_log10_p_min"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    g = load_groups()
    conf = set(load_refs()["hazard"])
    hl = g["hazard_list"]
    is_conf = hl.apply(lambda xs: any(h in conf for h in xs))
    is_h08 = hl.apply(lambda xs: "H08" in xs)
    is_h13 = hl.apply(lambda xs: "H13" in xs)
    is_h16 = hl.apply(lambda xs: "H16" in xs)
    w1999 = g["month"] == "1999-12"
    lines = ["# Y0. Reconciliation of alert-group counts (descriptive)", "",
             "Source: `data/neiss/ext/alert_groups.parquet` (the alert groups of run E2-A1-D1-s0). A group is counted once even when it matches two hazards.", "",
             "| Window | Alert groups | Positive groups (X1 label) | Confirmatory-matched | H08-matched | H13-matched | H16-matched |",
             "|---|---|---|---|---|---|---|"]
    for name, mask in (("1999-12 to 2024-12 (all evaluated months)", pd.Series(True, index=g.index)),
                       ("1999-12 only", w1999), ("2000-01 to 2024-12", ~w1999)):
        lines.append("| %s | %d | %d | %d | %d | %d | %d |" % (
            name, mask.sum(), g.loc[mask, "label"].sum(), (is_conf & mask).sum(), (is_h08 & mask).sum(),
            (is_h13 & mask).sum(), (is_h16 & mask).sum()))
    pos = g["label"] == 1
    only_dev = pos & ~is_conf
    lines += ["", "Positive groups (label 1) that match no confirmatory hazard (only H08 or H13): %d." % only_dev.sum(),
              "Positive groups that match a confirmatory hazard: %d. Groups matching both a confirmatory hazard and H08 or H13: %d." % (
                  (pos & is_conf).sum(), (is_conf & (is_h08 | is_h13)).sum()),
              "Share positive over all evaluated months: %.4f; over 2000-2024: %.4f." % (
                  pos.mean(), g.loc[~w1999, "label"].mean()), ""]
    rows = []
    for f in FEATS:
        rows.append({"feature": f, "median_confirmatory_matched": float(g.loc[is_conf, f].median()),
                     "median_other": float(g.loc[~is_conf, f].median()),
                     "mean_confirmatory_matched": float(g.loc[is_conf, f].mean()), "mean_other": float(g.loc[~is_conf, f].mean())})
    fm = pd.DataFrame(rows)
    fm.to_csv(OUT / "feature_medians.csv", index=False)
    lines += ["## Feature values in groups matched to a confirmatory hazard and in all other groups", "",
              "| Feature | Median, matched | Median, other | Mean, matched | Mean, other |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append("| %s | %.3g | %.3g | %.3g | %.3g |" % (r["feature"], r["median_confirmatory_matched"], r["median_other"],
                                                        r["mean_confirmatory_matched"], r["mean_other"]))
    (OUT / "reconcile.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
