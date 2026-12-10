"""Fig. 2: hazards flagged before reference against alert groups read per year (exploratory).

(a) rankings of the term burst alerts (p value, learned GB and LR, forward protocol), with EARS C3 and CUSUM on
    terms at matched workload and the burst product-code detector at its own workload.
(b) topic consolidation, alone (every topic-opening group read) and combined with the learned ranking.
Data: analysis/explore_budget.csv, ext/base_budget.csv, ext/topics.csv, ext2/surveillance_baselines.csv,
      ext2/rank_topics.csv, results.csv.
"""
import pandas as pd
from matplotlib.lines import Line2D

from _common import A, COL, EXP, EXT, EXT2, P, WIDTH, fs, save, style

XT = [10, 30, 100, 300, 1000]


def axis(ax):
    ax.set_xscale("log")
    ax.set_xlim(7, 1500)
    ax.set_ylim(-0.3, 10.0)
    ax.set_xticks(XT)
    ax.set_xticklabels(["10", "30", "100", "300", "1,000"])
    ax.minorticks_off()
    ax.set_yticks([0, 2, 4, 6, 8])
    ax.grid(axis="y", color="#E6E6E6", linewidth=0.5)
    ax.set_axisbelow(True)
    for x in (10, 50):
        ax.axvline(x, color=P["neutral"], linewidth=0.7, linestyle=(0, (3, 2)), zorder=0)
    ax.text(10 * 1.04, 9.95, "10 per year", fontsize=6.5, color="#6E6E6E", va="top")
    ax.text(50 * 1.04, 9.95, "50 per year", fontsize=6.5, color="#6E6E6E", va="top")
    ax.set_xlabel("Alert groups read per year")


def main():
    style(7.5)
    per_year = pd.read_csv(A / "explore_budget.csv").query("score == 'p'").set_index("groups_per_month")["groups_per_year"]
    b = pd.read_csv(EXT / "base_budget.csv")
    sv = pd.read_csv(EXT2 / "surveillance_baselines.csv")
    rt = pd.read_csv(EXT2 / "rank_topics.csv")
    topics = pd.read_csv(EXT / "topics.csv")
    res = pd.read_csv(EXP / "results.csv")
    codes = res[(res["arm"] == "A2") & (res["data"] == "D1")].set_index("metric")["value"]
    fig, axes = fs.subplots(1, 2, width=WIDTH, height=2.7, sharey=True)

    ax = axes[0]
    for name, key, ls, mk, lab in (("p value", "p value", "-", "o", "$p$-value ranking"),
                                   ("forward logit", "lr forward", "-", "o", "Learned (LR)"),
                                   ("forward gbm", "gb forward", "-", "o", "Learned (GB)")):
        d = b[b["ranking"] == name].sort_values("groups_per_month")
        ax.plot([per_year[k] for k in d["groups_per_month"]], d["flagged_before"], ls, marker=mk, color=COL[key],
                markersize=3.2, linewidth=1.3, label=lab, zorder=3 if key == "gb forward" else 2)
    for det, mk, lab in (("EARS C3, terms", "s", "EARS C3, terms"), ("CUSUM, terms", "v", "CUSUM, terms")):
        d = sv[(sv["detector"] == det) & (sv["K"] != "all")].copy()
        d["K"] = d["K"].astype(int)
        d = d.sort_values("K")
        ax.plot(d["groups_per_year"], d["flagged"], "--", marker=mk, color="#8C8C8C", markersize=3.0, linewidth=0.9,
                label=lab, zorder=1)
    ax.plot([codes["test/alert_groups_per_year"]], [codes["test/n_detected_before"]], marker="^", markersize=9,
            color=P["ink"], linestyle="none", zorder=0.5, markerfacecolor="none", markeredgewidth=0.8, label="Product codes")
    axis(ax)
    ax.set_ylabel("Hazards flagged before reference (of 17)")
    ax.set_title("(a) Ranking the alerts", loc="left", fontsize=7.5, pad=3)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.02, -0.2), ncol=2, fontsize=6.5, handlelength=1.8, labelspacing=0.25, columnspacing=0.8)

    ax = axes[1]
    every = topics[topics["encoder"].str.startswith("none")].iloc[0]
    ax.plot([every["new_topics_per_year"]], [every["flagged_before"]], marker="D", color=P["ink"], markersize=3.6,
            linestyle="none", zorder=4)
    ax.annotate("Every group read", (every["new_topics_per_year"], every["flagged_before"]), xytext=(-5, 4),
                textcoords="offset points", ha="right", va="bottom", fontsize=6.5)
    for enc, colour, lab in (("transformer", COL["consolidation"], "Transformer topics"), ("lsa 1997-1999", COL["lsa"], "LSA topics")):
        d = topics[(topics["encoder"] == enc)].sort_values("new_topics_per_year")
        d = d[d["new_topics_per_year"] >= 7]
        ax.plot(d["new_topics_per_year"], d["flagged_before"], ":", marker="s", color=colour, markersize=3.0, linewidth=1.0, zorder=2,
                label=lab)
    for enc, tau, colour, lab in (("transformer", 0.8, COL["consolidation"], "Transformer + GB"),
                                  ("lsa", 0.8, COL["lsa"], "LSA + GB")):
        d = rt[(rt["encoder"] == enc) & (rt["tau"] == tau) & (rt["ranking"] == "GB forward")].sort_values("K")
        ax.plot(d["groups_per_year"], d["flagged"], "-", marker="o", color=colour, markersize=3.2, linewidth=1.3, zorder=4,
                label=lab)
    d = b[b["ranking"] == "forward gbm"].sort_values("groups_per_month")
    ax.plot([per_year[k] for k in d["groups_per_month"]], d["flagged_before"], "-", color=COL["gb forward"], linewidth=0.9,
            alpha=0.45, label="GB alone")
    axis(ax)
    ax.set_title("(b) Consolidating repeats first", loc="left", fontsize=7.5, pad=3)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.02, -0.2), ncol=2, fontsize=6.5, handlelength=1.8, labelspacing=0.25, columnspacing=0.8)
    fig.subplots_adjust(left=0.085, right=0.995, top=0.93, bottom=0.335, wspace=0.08)
    save(fig, "fig_frontier")


if __name__ == "__main__":
    main()
