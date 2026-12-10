"""Consolidate alert groups into topics, in time order (extension X5).

An alert group joins the most similar earlier topic when the cosine similarity of its case centroid with the
topic centroid is at least tau; otherwise it opens a new topic. Only alert groups that open a topic need review.

Usage: python alert_topics.py <ext_dir> <reference_dates.csv> <out_dir> <name>=<embeddings.npy> [...]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TAUS = [0.5, 0.6, 0.7, 0.8, 0.9]


def centroids(emb_file, rows, offsets):
    E = np.load(emb_file, mmap_mode="r")
    out = np.zeros((len(offsets) - 1, E.shape[1]), dtype=np.float32)
    for i in range(len(offsets) - 1):
        v = np.asarray(E[np.sort(rows[offsets[i]:offsets[i + 1]])], dtype=np.float32).mean(axis=0)
        n = np.linalg.norm(v)
        out[i] = v / n if n > 0 else v
    return out


def consolidate(C, tau):
    """Return, for each alert group in order, whether it opens a new topic."""
    dim = C.shape[1]
    sums = np.zeros((1024, dim), dtype=np.float32)
    cents = np.zeros((1024, dim), dtype=np.float32)
    n_topics = 0
    opens = np.zeros(len(C), dtype=bool)
    for i, v in enumerate(C):
        if n_topics:
            sims = cents[:n_topics] @ v
            j = int(np.argmax(sims))
            if sims[j] >= tau:
                sums[j] += v
                cents[j] = sums[j] / np.linalg.norm(sums[j])
                continue
        if n_topics == len(sums):
            sums = np.vstack([sums, np.zeros_like(sums)])
            cents = np.vstack([cents, np.zeros_like(cents)])
        sums[n_topics] = v
        cents[n_topics] = v
        n_topics += 1
        opens[i] = True
    return opens


def score(groups, opens, refs, years):
    kept = groups[opens]
    flagged = 0
    for _, r in refs.iterrows():
        mine = kept[kept["hazard_list"].apply(lambda xs: r["hazard"] in xs)]
        flagged += bool((mine["alert_date"] < r["reference_date"]).any())
    return int(opens.sum()), round(float(opens.sum()) / years, 1), flagged


def main(ext_dir, ref_file, out_dir, *encoders):
    ext, out = Path(ext_dir), Path(out_dir)
    groups = pd.read_parquet(ext / "alert_groups.parquet").sort_values(["t", "group"]).reset_index(drop=True)
    order = pd.read_parquet(ext / "alert_groups.parquet")[["month", "group"]].reset_index().merge(
        groups[["month", "group"]].reset_index(), on=["month", "group"], suffixes=("_file", "_sorted")).sort_values("index_sorted")
    groups["hazard_list"] = groups["hazards"].apply(lambda s: [h for h in s.split(";") if h])
    refs = pd.read_csv(ref_file, parse_dates=["reference_date"])
    refs = refs[refs["set"] == "confirmatory"]
    years = (groups["t"].max() - groups["t"].min() + 1) / 12.0
    z = np.load(ext / "alert_group_cases.npz")
    rows = []
    total, per_year, flagged = score(groups, np.ones(len(groups), dtype=bool), refs, years)
    rows.append({"encoder": "none (every alert group read)", "tau": "", "topics": total, "new_topics_per_year": per_year, "flagged_before": flagged})
    seen = set()
    opens = np.array([not (t in seen or seen.add(t)) for t in groups["top_term"]])
    total, per_year, flagged = score(groups, opens, refs, years)
    rows.append({"encoder": "lexical (same top term)", "tau": "", "topics": total, "new_topics_per_year": per_year, "flagged_before": flagged})
    for spec in encoders:
        name, path = spec.split("=", 1)
        C = centroids(path, z["rows"], z["offsets"])[order["index_file"].to_numpy()]
        for tau in TAUS:
            total, per_year, flagged = score(groups, consolidate(C, tau), refs, years)
            rows.append({"encoder": name, "tau": tau, "topics": total, "new_topics_per_year": per_year, "flagged_before": flagged})
            print(rows[-1], flush=True)
    res = pd.DataFrame(rows)
    res["hazards"] = len(refs)
    res.to_csv(out / "topics.csv", index=False)
    print(res.to_string())


if __name__ == "__main__":
    main(*sys.argv[1:])
