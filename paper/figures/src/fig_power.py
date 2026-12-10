"""Fig. 3: probability that a synthetic hazard raises a term alert within 12 months.
(a) a brand-new word (X3), by plateau and ramp; (b) an existing word whose rate is multiplied by a ratio from the
start (Z3, 20 terms per decile), by frequency decile; ratio 1 is the real data, i.e. the term's own background alerts.
Data: analysis/ext/inject_summary.csv, analysis/ext3/power_existing_summary.csv (Z3, 20 terms per decile).
"""
import numpy as np
import pandas as pd

from _common import EXT, EXT3, P, WIDTH, fmt_prob, fs, save, style


def heat(ax, mat, xl, yl, cmap):
    im = ax.pcolormesh(np.arange(mat.shape[1] + 1) - 0.5, np.arange(mat.shape[0] + 1) - 0.5, mat, cmap=cmap, vmin=0, vmax=1, rasterized=False)
    ax.set_xlim(-0.5, mat.shape[1] - 0.5)
    ax.set_ylim(mat.shape[0] - 0.5, -0.5)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat[i, j]
            ax.text(j, i, fmt_prob(v), ha="center", va="center", fontsize=6.5, color="white" if v > 0.42 else P["ink"])
    ax.set_xticks(range(len(xl)))
    ax.set_xticklabels(xl)
    ax.set_yticks(range(len(yl)))
    ax.set_yticklabels(yl)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    return im


def main():
    style(7.5)
    s = pd.read_csv(EXT / "inject_summary.csv")
    p = s.pivot(index="plateau", columns="ramp", values="p_alert_12m").sort_index(ascending=False)
    e = pd.read_csv(EXT3 / "power_existing_summary.csv")
    q = e.pivot(index="decile", columns="ratio", values="p_alert_12m").sort_index(ascending=False)
    base = e[e["ratio"] == 1.0].set_index("decile")["median_baseline_cases_per_year"]
    fig, axes = fs.subplots(1, 2, width=WIDTH, height=2.15)
    cmap = "house_seq"
    heat(axes[0], p.to_numpy(), [str(c) for c in p.columns], ["%g" % v for v in p.index], cmap)
    axes[0].set_xlabel("Months to reach the plateau")
    axes[0].set_ylabel("Plateau, cases per month")
    axes[0].set_title("(a) A new word", loc="left", fontsize=7.5, pad=3)
    im = heat(axes[1], q.to_numpy(), ["%g" % c for c in q.columns], ["%d (%s)" % (d, "%.0f" % base.loc[d] if base.loc[d] >= 10 else "%.1f" % base.loc[d]) for d in q.index], cmap)
    axes[1].set_xlabel("Rate ratio injected")
    axes[1].set_ylabel("Decile (baseline cases per year)")
    axes[1].set_title("(b) An existing word", loc="left", fontsize=7.5, pad=3)
    fig.subplots_adjust(left=0.105, right=0.885, top=0.91, bottom=0.17, wspace=0.42)
    cax = fig.add_axes([0.905, 0.17, 0.018, 0.74])
    cb = fig.colorbar(im, cax=cax, ticks=[0, 0.5, 1])
    cb.solids.set_rasterized(False)
    cb.outline.set_linewidth(0.4)
    cb.ax.tick_params(labelsize=6.8, length=2)
    cb.set_label("Probability of an alert within 12 months", fontsize=6.8)
    save(fig, "fig_power")


if __name__ == "__main__":
    main()
