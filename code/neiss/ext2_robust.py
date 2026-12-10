"""Y3: robustness of the forward gradient-boosting ranker (exploratory).

Variants (fixed in extension_protocol.md, addendum 2):
  X1 repro   the X1 settings, refitted here as a reproduction check (must equal X1's forward GB)
  P          X1 settings, every group matched to H08 or H13 removed from the training sets
  S1         shallow: 100 iterations, learning rate 0.1, maximum depth 2
  S2         deep: 400 iterations, learning rate 0.05, maximum depth 6
  S3         unweighted: X1 settings without balanced class weights
Paired sign tests of each of P, S1, S2, S3 against the p-value ranking at K = 1, 2, 5 (12 tests, Holm).

Usage: python ext2_robust.py
"""
import json

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score

from ext2_common import (BUDGETS, OUT, TEST_BUDGETS, holm, load_groups, load_refs, names, paired_bootstrap,
                         per_hazard, sign_test, topk)
from rank_alerts import BASE, MIN_POSITIVES

SETTINGS = {
    "X1 repro": dict(max_iter=200, learning_rate=0.05, max_depth=3, l2_regularization=1.0, class_weight="balanced"),
    "P (no H08, H13 in training)": dict(max_iter=200, learning_rate=0.05, max_depth=3, l2_regularization=1.0, class_weight="balanced"),
    "S1 shallow": dict(max_iter=100, learning_rate=0.1, max_depth=2, l2_regularization=1.0, class_weight="balanced"),
    "S2 deep": dict(max_iter=400, learning_rate=0.05, max_depth=6, l2_regularization=1.0, class_weight="balanced"),
    "S3 unweighted": dict(max_iter=200, learning_rate=0.05, max_depth=3, l2_regularization=1.0, class_weight=None),
}


def forward(df, X, ref_date, params, drop_mask=None):
    s = df["neg_log10_p_min"].to_numpy(float).copy()
    years, ap_y, ap_w = [], [], []
    label = df["label"].to_numpy()
    for year in sorted(df["year"].unique()):
        cut = pd.Timestamp(year, 1, 1)
        train = (df["year"] < year).to_numpy().copy()
        if drop_mask is not None:
            train &= ~drop_mask
        y = df["hazard_list"].apply(lambda xs: any(h in ref_date and ref_date[h] < cut for h in xs)).to_numpy().astype(int)
        if y[train].sum() < MIN_POSITIVES:
            continue
        model = HistGradientBoostingClassifier(random_state=0, **params).fit(X[train], y[train])
        test = (df["year"] == year).to_numpy()
        s[test] = model.predict_proba(X[test])[:, 1]
        years.append(int(year))
        if label[test].sum() > 0:
            ap_y.append(average_precision_score(label[test], s[test]))
            ap_w.append(int(label[test].sum()))
    return s, years, float(np.average(ap_y, weights=ap_w))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    g = load_groups()
    refs = load_refs()
    refs_all = load_refs(confirmatory=False)
    ref_date = dict(zip(refs_all["hazard"], refs_all["reference_date"]))
    X = g[BASE].to_numpy(float)
    dev = g["hazard_list"].apply(lambda xs: "H08" in xs or "H13" in xs).to_numpy()
    budget, per, meta = [], {}, {}
    pv = {k: per_hazard(g[topk(g, g["neg_log10_p_min"], k)], refs) for k in BUDGETS}
    for name, params in SETTINGS.items():
        s, years, ap = forward(g, X, ref_date, params, dev if name.startswith("P") else None)
        meta[name] = {"first_model_year": years[0], "years_with_model": len(years), "average_precision_weighted": round(ap, 3)}
        if name == "X1 repro":
            meta[name]["max_abs_diff_to_X1_scores"] = float(np.nanmax(np.abs(s - g["forward_gbm"].to_numpy())))
        for k in BUDGETS:
            ph = per_hazard(g[topk(g, s, k)], refs)
            per[(name, k)] = ph
            budget.append({"variant": name, "K": k, "flagged": int(ph["flagged"].sum()), "m12": int(ph["m12"].sum())})
        print(name, meta[name], [b["flagged"] for b in budget if b["variant"] == name], flush=True)
    budget = pd.DataFrame(budget)
    budget.to_csv(OUT / "robust_budget.csv", index=False)
    tests = []
    for name in list(SETTINGS)[1:]:
        for k in TEST_BUDGETS:
            A, B = per[(name, k)]["flagged"], pv[k]["flagged"].reindex(per[(name, k)].index)
            n10, n01, p, pmin = sign_test(A, B)
            lo, hi = paired_bootstrap(A.to_numpy(), B.to_numpy())
            tests.append({"variant": name, "K": k, "variant_flagged": int(A.sum()), "p_value_flagged": int(B.sum()),
                          "variant_only": names(A.index[A & ~B]), "p_value_only": names(A.index[~A & B]),
                          "n_variant_only": n10, "n_p_only": n01, "p_sign": p, "p_min": pmin, "boot_lo": lo, "boot_hi": hi})
    for t, q in zip(tests, holm([t["p_sign"] for t in tests])):
        t["p_holm"] = q
    tests = pd.DataFrame(tests)
    tests.to_csv(OUT / "robust_tests.csv", index=False)
    (OUT / "robust_meta.json").write_text(json.dumps(meta, indent=1))
    piv = budget.pivot(index="variant", columns="K", values="flagged").reindex(list(SETTINGS))
    piv12 = budget.pivot(index="variant", columns="K", values="m12").reindex(list(SETTINGS))
    lines = ["# Y3. Robustness of the forward GB ranker (exploratory)", "",
             "Files: `robust_budget.csv`, `robust_tests.csv`, `robust_meta.json`. p-value ranking for reference: flagged 2, 3, 3, 3, 4, 6, 7 at K = 1, 2, 3, 5, 10, 20, 50 (X1).", "",
             "| Variant | First model year | Forward AP | Flagged at K = 1, 2, 3, 5, 10, 20, 50 | 12+ at the same K |", "|---|---|---|---|---|"]
    for name in SETTINGS:
        lines.append("| %s | %d | %.3f | %s | %s |" % (name, meta[name]["first_model_year"], meta[name]["average_precision_weighted"],
                                                     ", ".join(str(v) for v in piv.loc[name]), ", ".join(str(v) for v in piv12.loc[name])))
    lines += ["", "Reproduction check: largest absolute difference between the refitted X1 scores and the X1 score file: %.3g." % meta["X1 repro"]["max_abs_diff_to_X1_scores"], "",
              "## Each variant against the p-value ranking (flagged before reference; Holm over 12)", "",
              "| Variant | K | Variant | p value | Variant only | p value only | p | min p | Holm p | diff (95% bootstrap) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in tests.iterrows():
        lines.append("| %s | %d | %d | %d | %s | %s | %.3f | %.3f | %.3f | %+.2f to %+.2f |" % (
            r.variant, r.K, r.variant_flagged, r.p_value_flagged, r.variant_only or "none", r.p_value_only or "none",
            r.p_sign, r.p_min, r.p_holm, r.boot_lo, r.boot_hi))
    (OUT / "robust.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
