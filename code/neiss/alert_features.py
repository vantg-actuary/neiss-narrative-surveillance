"""Features and labels for the alert groups of one term-detector run (extension X1).

Every feature is computed from NEISS cases up to the alert month only. One row per alert group.
Also saves, for each group, the row numbers of the recent-window cases that contain its top term
(at most 200, the earliest), which the text-feature script reads.

Usage: python alert_features.py <run_dir> <counts_dir> <table.parquet> <reference_dates.csv> <out_dir>
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

RECENT, MAX_CASES = 12, 200
ADMITTED = {"2", "4", "5", "8"}   # NEISS disposition: transferred, admitted, held for observation, died


def entropy_and_top(values):
    if len(values) == 0:
        return 0.0, 0.0, ""
    counts = pd.Series(values).value_counts()
    p = counts.to_numpy() / counts.sum()
    return float(-(p * np.log(p)).sum()), float(p[0]), str(counts.index[0])


def main(run_dir, counts_dir, table, ref_file, out_dir):
    run, cdir, out = Path(run_dir), Path(counts_dir), Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    al = pd.read_csv(run / "alerts.csv", parse_dates=["alert_date"])
    al["hazards"] = al["hazards"].fillna("")
    al["p"] = al["p"].clip(lower=1e-300)
    months = json.loads((cdir / "months.json").read_text())
    docs = pd.read_parquet(cdir / "docs.parquet")
    m = docs["m"].to_numpy()
    tab = pd.read_parquet(table, columns=["date", "case", "product_1", "diagnosis", "disposition", "sex",
                                          "age_years", "narrative"]).sort_values(["date", "case"]).reset_index(drop=True)
    assert (tab["case"].to_numpy() == docs["case"].to_numpy()).all(), "table and count files are not in the same order"
    code = tab["product_1"].astype(str).to_numpy()
    diag = tab["diagnosis"].astype(str).to_numpy()
    admitted = tab["disposition"].astype(str).isin(ADMITTED).to_numpy()
    male = (tab["sex"].astype(str) == "1").to_numpy()
    age = tab["age_years"].to_numpy(dtype=float)
    nlen = tab["narrative"].str.len().to_numpy(dtype=float)
    del tab

    X = sparse.load_npz(cdir / "terms_X.npz").tocsc()
    vocab = json.loads((cdir / "terms_vocab.json").read_text())
    col = {v: j for j, v in enumerate(vocab)}
    n_months = len(months)
    starts = np.searchsorted(m, np.arange(n_months), side="left")
    ends = np.searchsorted(m, np.arange(n_months), side="right")
    # rows are sorted by date, so the first row of a column gives the month a term was first seen
    first_row = np.array([X.indices[X.indptr[j]] if X.indptr[j + 1] > X.indptr[j] else -1 for j in range(X.shape[1])])
    first_month = np.where(first_row >= 0, m[np.clip(first_row, 0, None)], -1)
    mean_len_month = np.array([nlen[starts[t]:ends[t]].mean() for t in range(n_months)])

    refs = pd.read_csv(ref_file)
    known = set(refs.loc[refs["reference_date"].notna(), "hazard"])

    rows, case_rows, offsets = [], [], [0]
    for (month, group), g in al.groupby(["month", "group"], sort=True):
        t = int(g["t"].iloc[0])
        top = g.sort_values(["p", "recent"], ascending=[True, False]).iloc[0]
        j = col[top["unit"]]
        lo, hi = starts[t - RECENT + 1], ends[t]
        idx = X.indices[X.indptr[j]:X.indptr[j + 1]]
        idx = idx[(idx >= lo) & (idx < hi)]
        code_h, code_top, top_code = entropy_and_top(code[idx])
        diag_h, diag_top, _ = entropy_and_top(diag[idx])
        hz = sorted({h for cell in g["hazards"] for h in cell.split(";") if h})
        seen = [t - first_month[col[u]] for u in g["unit"]]
        window_len = nlen[lo:hi].mean()
        rows.append({
            "month": month, "group": int(group), "t": t, "alert_date": g["alert_date"].iloc[0], "top_term": top["unit"],
            "hazards": ";".join(hz), "label": int(any(h in known for h in hz)),
            "log_rr_max": float(np.log(g["rr"].max())), "neg_log10_p_min": float(-np.log10(g["p"].min())),
            "recent_max": int(g["recent"].max()), "recent_sum": int(g["recent"].sum()), "base_max": int(g["base"].max()),
            "n_terms": int(len(g)), "share_terms_new": float((g["base"] == 0).mean()),
            "months_since_first_seen": int(min(seen)), "n_psu_max": int(g["n_psu"].max()),
            "psu_per_case": float(g["n_psu"].max() / max(g["recent"].max(), 1)),
            "code_top_share": code_top, "code_entropy": code_h, "diag_top_share": diag_top, "diag_entropy": diag_h,
            "share_admitted": float(admitted[idx].mean()) if len(idx) else 0.0,
            "age_mean": float(np.nanmean(age[idx])) if len(idx) else 0.0,
            "share_under5": float((age[idx] < 5).mean()) if len(idx) else 0.0,
            "share_male": float(male[idx].mean()) if len(idx) else 0.0,
            "rel_narrative_len": float(nlen[idx].mean() / window_len) if len(idx) else 1.0,
            "term_chars": len(top["unit"]), "is_bigram": int(" " in top["unit"]),
            "top_code": top_code, "n_cases_top": int(len(idx)),
        })
        keep = idx[:MAX_CASES]
        case_rows.append(keep)
        offsets.append(offsets[-1] + len(keep))
    feats = pd.DataFrame(rows)
    feats.to_parquet(out / "alert_groups.parquet", index=False)
    np.savez_compressed(out / "alert_group_cases.npz", rows=np.concatenate(case_rows).astype(np.int64),
                        offsets=np.array(offsets, dtype=np.int64))
    pd.Series(mean_len_month, index=months, name="mean_narrative_chars").to_csv(out / "narrative_length_by_month.csv")
    print(len(feats), "alert groups;", int(feats["label"].sum()), "labelled positive;",
          feats.loc[feats["label"] == 1, "hazards"].str.split(";").explode().value_counts().to_dict())


if __name__ == "__main__":
    main(*sys.argv[1:6])
