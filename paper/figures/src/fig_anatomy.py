"""Fig. 3: (a) what the forward GB ranker uses (permutation importance, no sign); (b) alert groups per hazard,
before and after its reference date. Data: analysis/ext/base_importance.csv, analysis/ext/fragmentation.csv.
Feature names are those of the methods text and Table 3.
"""
import pandas as pd

from _common import EXT, P, SHORT, WIDTH, fs, save, style

NAME = {"months_since_first_seen": "Months since term\nfirst seen", "n_terms": "Terms in alert group",
        "log_rr_max": "Log rate ratio", "n_psu_max": "Hospitals", "code_entropy": "Product-code entropy",
        "code_top_share": "Share of commonest\nproduct code", "age_mean": "Mean age", "neg_log10_p_min": r"$-\log_{10}\,p$"}


def main():
    style(7.5)
    imp = pd.read_csv(EXT / "base_importance.csv").head(8).iloc[::-1]
    frag = pd.read_csv(EXT / "fragmentation.csv").sort_values("alert_groups")
    fig, axes = fs.subplots(1, 2, width=WIDTH, height=2.35)
    ax = axes[0]
    ax.barh([NAME[f] for f in imp["feature"]], imp["permutation_importance"], color=P["main"], height=0.62)
    ax.set_xlabel("Permutation importance")
    ax.set_title("(a) Ranker features", loc="left", fontsize=7.5, pad=3)
    ax.set_xticks([0, 0.05, 0.10])
    ax = axes[1]
    names = [SHORT[h] for h in frag["hazard"]]
    ax.barh(names, frag["alert_groups"], color=P["neutral"], height=0.62, label="After reference")
    ax.barh(names, frag["alert_groups_before_reference"], color=P["main"], height=0.62, label="Before reference")
    ax.set_xlabel("Alert groups")
    ax.set_title("(b) Alert groups per hazard", loc="left", fontsize=7.5, pad=3)
    ax.legend(loc="lower right", fontsize=6.8, handlelength=1.0)
    for ax in axes:
        ax.grid(axis="x", color="#E6E6E6", linewidth=0.5)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0, labelsize=6.8)
    fig.subplots_adjust(left=0.215, right=0.99, top=0.92, bottom=0.17, wspace=0.62)
    save(fig, "fig_anatomy")


if __name__ == "__main__":
    main()
