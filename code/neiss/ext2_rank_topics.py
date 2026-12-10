"""Y2: learned ranking combined with topic consolidation (exploratory).

For each encoder of X5 and each tau: consolidate exactly as in X5 (alert_topics.py), keep the groups that open a
topic, then read the top K of these in each month under (a) the forward GB score and (b) the p-value ranking.
Reproduction check: with every opening group read, the counts must equal analysis/ext/topics.csv.

Usage: python ext2_rank_topics.py transformer=<embeddings.npy> lsa=<embeddings.npy>
"""
import sys

import numpy as np
import pandas as pd

from alert_topics import TAUS, centroids, consolidate
from ext2_common import BUDGETS, DATA_EXT, EXT, OUT, load_groups, load_refs, per_hazard, topk


def main(*encoders):
    OUT.mkdir(parents=True, exist_ok=True)
    refs = load_refs()
    g = load_groups()
    file_order = pd.read_parquet(DATA_EXT / "alert_groups.parquet")[["month", "group"]].reset_index()
    sorted_g = g.sort_values(["t", "group"]).reset_index()
    order = file_order.merge(sorted_g[["month", "group", "index"]].rename(columns={"index": "g_index"}).reset_index().rename(
        columns={"index": "pos_sorted"}), on=["month", "group"]).sort_values("pos_sorted")
    years = (g["t"].max() - g["t"].min() + 1) / 12.0
    z = np.load(DATA_EXT / "alert_group_cases.npz")
    topics_ref = pd.read_csv(EXT / "topics.csv")
    rows, checks = [], []
    for spec in encoders:
        name, path = spec.split("=", 1)
        C = centroids(path, z["rows"], z["offsets"])[order["index"].to_numpy()]
        for tau in TAUS:
            opens_sorted = consolidate(C, tau)
            opens = np.zeros(len(g), bool)
            opens[order["g_index"].to_numpy()[opens_sorted]] = True
            sub = g[opens]
            all_ph = per_hazard(sub, refs)
            ref_row = topics_ref[(topics_ref["encoder"] == ("transformer" if name == "transformer" else "lsa 1997-1999")) &
                                 (topics_ref["tau"].astype(str) == str(tau))]
            checks.append({"encoder": name, "tau": tau, "topics": int(opens.sum()), "flagged_all_read": int(all_ph["flagged"].sum()),
                           "x5_topics": int(ref_row["topics"].iloc[0]) if len(ref_row) else None,
                           "x5_flagged": int(ref_row["flagged_before"].iloc[0]) if len(ref_row) else None})
            rows.append({"encoder": name, "tau": tau, "ranking": "all opening groups", "K": None,
                         "groups_per_year": round(len(sub) / years, 1), "flagged": int(all_ph["flagged"].sum()), "m12": int(all_ph["m12"].sum())})
            for rname, col in (("GB forward", "forward_gbm"), ("p value", "neg_log10_p_min")):
                for k in BUDGETS:
                    keep = topk(sub, sub[col], k)
                    ph = per_hazard(sub[keep], refs)
                    rows.append({"encoder": name, "tau": tau, "ranking": rname, "K": k,
                                 "groups_per_year": round(keep.sum() / years, 1), "flagged": int(ph["flagged"].sum()), "m12": int(ph["m12"].sum())})
            print(checks[-1], flush=True)
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "rank_topics.csv", index=False)
    chk = pd.DataFrame(checks)
    chk.to_csv(OUT / "rank_topics_check.csv", index=False)
    lines = ["# Y2. Learned ranking combined with topic consolidation (exploratory)", "",
             "Files: `rank_topics.csv`, `rank_topics_check.csv`. Groups read per year are actual (a month with fewer opening groups than K reads fewer). Without consolidation (X1), GB forward flags 2, 5, 5, 6, 6, 7, 8 and the p-value ranking 2, 3, 3, 3, 4, 6, 7 at K = 1, 2, 3, 5, 10, 20, 50 (12 to 599 groups per year).", "",
             "Reproduction check against X5 (every opening group read): %s." % (
                 "all match" if ((chk["topics"] == chk["x5_topics"]) & (chk["flagged_all_read"] == chk["x5_flagged"])).all() else "MISMATCH, see rank_topics_check.csv"), ""]
    for name in res["encoder"].unique():
        lines += ["## Encoder: %s" % name, "", "| tau | Ranking | " + " | ".join("K=%d" % k for k in BUDGETS) + " | All opening groups |",
                  "|---|---|" + "---|" * (len(BUDGETS) + 1)]
        for tau in TAUS:
            allr = res[(res.encoder == name) & (res.tau == tau) & (res.ranking == "all opening groups")].iloc[0]
            for rname in ("GB forward", "p value"):
                d = res[(res.encoder == name) & (res.tau == tau) & (res.ranking == rname)]
                lines.append("| %g | %s | %s | %d (%.1f/yr) |" % (tau, rname, " | ".join(
                    "%d (%.1f/yr)" % (r.flagged, r.groups_per_year) for _, r in d.iterrows()), allr.flagged, allr.groups_per_year))
        lines.append("")
    (OUT / "rank_topics.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:])
