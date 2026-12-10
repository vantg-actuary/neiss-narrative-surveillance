"""Learned ranking of alert groups (extension X1, and X2 when text features are supplied).

Protocols, fixed in extension_protocol.md:
  forward  train on years before Y with the hazards recognised before Y, score year Y (what could have been run)
  loho     leave one hazard out, with years split in two folds so every score is out of sample (upper bound)
Models: gradient boosting and logistic regression with fixed settings. Nothing is tuned.

Usage: python rank_alerts.py <alert_groups.parquet> <reference_dates.csv> <out_dir> <name> [<text_features.parquet>]
Writes <out_dir>/<name>_budget.csv, <name>_scores.parquet, <name>_summary.json, <name>_importance.csv
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASE = ["log_rr_max", "neg_log10_p_min", "recent_max", "recent_sum", "base_max", "n_terms", "share_terms_new",
        "months_since_first_seen", "n_psu_max", "psu_per_case", "code_top_share", "code_entropy", "diag_top_share",
        "diag_entropy", "share_admitted", "age_mean", "share_under5", "share_male", "rel_narrative_len",
        "term_chars", "is_bigram"]
BUDGETS = [1, 2, 3, 5, 10, 20, 50]
MIN_POSITIVES = 20


def gbm():
    return HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_depth=3, l2_regularization=1.0,
                                          class_weight="balanced", random_state=0)


def logit():
    return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, class_weight="balanced", max_iter=2000))


def budget_table(df, score, refs, name):
    """Hazards flagged before reference when the top K groups of each month, by `score`, are read."""
    ranked = df.assign(_s=score).sort_values(["month", "_s", "recent_max"], ascending=[True, False, False])
    ranked["_rank"] = ranked.groupby("month").cumcount() + 1
    out = []
    for k in BUDGETS:
        kept = ranked[ranked["_rank"] <= k]
        before = m12 = 0
        for _, r in refs.iterrows():
            mine = kept[kept["hazard_list"].apply(lambda xs: r["hazard"] in xs)]
            if len(mine):
                lead = (r["reference_date"] - mine["alert_date"].min()).days / 30.44
                before += lead > 0
                m12 += lead >= 12
        out.append({"ranking": name, "groups_per_month": k, "flagged_before": int(before), "flagged_12m": int(m12)})
    return out


def main(feature_file, ref_file, out_dir, name, text_file=None):
    t0 = time.time()
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(feature_file)
    feats = list(BASE)
    if text_file:
        tf = pd.read_parquet(text_file)
        df = df.merge(tf, on=["month", "group"], how="left", validate="one_to_one")
        feats += [c for c in tf.columns if c not in ("month", "group")]
    df["year"] = df["month"].str[:4].astype(int)
    df["hazard_list"] = df["hazards"].apply(lambda s: [h for h in s.split(";") if h])
    refs_all = pd.read_csv(ref_file, parse_dates=["reference_date"])
    refs_all = refs_all[refs_all["reference_date"].notna()]
    ref_date = dict(zip(refs_all["hazard"], refs_all["reference_date"]))
    refs = refs_all[refs_all["set"] == "confirmatory"]
    X = df[feats].to_numpy(dtype=float)
    rows, summary, scores = [], {"features": feats, "n_groups": int(len(df)), "n_positive": int(df["label"].sum())}, {}

    rows += budget_table(df, df["neg_log10_p_min"].to_numpy(), refs, "p value")
    rows += budget_table(df, df["n_psu_max"].to_numpy(), refs, "hospitals")

    # forward protocol
    for model_name, make in (("gbm", gbm), ("logit", logit)):
        s = df["neg_log10_p_min"].to_numpy(dtype=float).copy()   # fallback ranking for years without a model
        trained, ap_y, ap_w, importances = [], [], [], []
        for year in sorted(df["year"].unique()):
            cut = pd.Timestamp(year, 1, 1)
            train = (df["year"] < year).to_numpy()
            y_train = df["hazard_list"].apply(lambda xs: any(h in ref_date and ref_date[h] < cut for h in xs)).to_numpy().astype(int)
            if y_train[train].sum() < MIN_POSITIVES:
                continue
            model = make().fit(X[train], y_train[train])
            test = (df["year"] == year).to_numpy()
            s[test] = model.predict_proba(X[test])[:, 1]
            trained.append(int(year))
            y_test = df["label"].to_numpy()[test]
            if y_test.sum() > 0:
                ap_y.append(average_precision_score(y_test, s[test]))
                ap_w.append(int(y_test.sum()))
                if model_name == "gbm":
                    pi = permutation_importance(model, X[test], y_test, scoring="average_precision", n_repeats=5, random_state=0)
                    importances.append(pi.importances_mean * y_test.sum())
        scores["forward_" + model_name] = s
        rows += budget_table(df, s, refs, "forward " + model_name)
        summary["forward_" + model_name] = {
            "years_with_model": trained, "first_model_year": trained[0] if trained else None,
            "average_precision_weighted": float(np.average(ap_y, weights=ap_w)) if ap_y else None,
            "average_precision_p_value_ranking": float(np.average(
                [average_precision_score(df["label"][df["year"] == y], df["neg_log10_p_min"][df["year"] == y])
                 for y in trained if df["label"][df["year"] == y].sum() > 0],
                weights=[df["label"][df["year"] == y].sum() for y in trained if df["label"][df["year"] == y].sum() > 0])) if trained else None}
        if model_name == "gbm" and importances:
            imp = np.sum(importances, axis=0) / np.sum(ap_w)
            pd.DataFrame({"feature": feats, "permutation_importance": imp}).sort_values(
                "permutation_importance", ascending=False).to_csv(out / (name + "_importance.csv"), index=False)

    # leave one hazard out, two year folds
    fold = (df["year"] % 2).to_numpy()
    label = df["label"].to_numpy()
    loho_rows, ap_h = [], []
    for _, r in refs.iterrows():
        h = r["hazard"]
        has_h = df["hazard_list"].apply(lambda xs: h in xs).to_numpy()
        s = np.zeros(len(df))
        for f in (0, 1):
            train = (fold != f) & ~has_h
            model = gbm().fit(X[train], label[train])
            s[fold == f] = model.predict_proba(X[fold == f])[:, 1]
        scores["loho_gbm_" + h] = s
        one = refs[refs["hazard"] == h]
        loho_rows.append(pd.DataFrame(budget_table(df, s, one, "loho gbm")))
        use = has_h | (label == 0)
        if has_h.sum() > 0:
            ap_h.append(average_precision_score(has_h[use], s[use]))
    lo = pd.concat(loho_rows).groupby(["ranking", "groups_per_month"], as_index=False)[["flagged_before", "flagged_12m"]].sum()
    rows += lo.to_dict("records")
    summary["loho_gbm"] = {"mean_average_precision_over_hazards": float(np.mean(ap_h)), "hazards": int(len(ap_h))}

    budget = pd.DataFrame(rows)
    budget.insert(0, "features", name)
    budget["hazards"] = len(refs)
    budget.to_csv(out / (name + "_budget.csv"), index=False)
    keep = df[["month", "group"]].copy()
    for k, v in scores.items():
        keep[k] = v
    keep.to_parquet(out / (name + "_scores.parquet"), index=False)
    summary["seconds"] = round(time.time() - t0, 1)
    (out / (name + "_summary.json")).write_text(json.dumps(summary, indent=1))
    print(budget.pivot_table(index="ranking", columns="groups_per_month", values="flagged_before", sort=False).to_string())
    print(json.dumps({k: v for k, v in summary.items() if k != "features"}))


if __name__ == "__main__":
    main(*sys.argv[1:6])
