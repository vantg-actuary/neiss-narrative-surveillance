"""Fig. 1: one row per hazard. Yearly matched cases as a shaded strip, the reference date, and the first
term-burst and product-code alerts. Message: whether a hazard can be flagged early depends on when its cases rise
relative to its reference date.

Data: analysis/ext2/hazard_cases_by_year.csv, runs E2-A1-D1-s0 and E2-A2-D1-s0 (hazards_scored.csv).
"""
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D

from _common import COL, EXP, EXT2, P, SHORT, WIDTH, fs, save, style

DOUBTFUL = {"H02", "H09"}   # doubtful early detections (paper Sect. 5.1)


def scored(run):
    d = sorted((EXP / "runs" / run).glob("a*"))[-1]
    return pd.read_csv(d / "hazards_scored.csv", parse_dates=["reference_date", "first_alert"]).set_index("hazard")


def frac_year(ts):
    return ts.year + (ts.dayofyear - 0.5) / (366 if ts.is_leap_year else 365)


def main():
    style(7.5)
    cases = pd.read_csv(EXT2 / "hazard_cases_by_year.csv")
    a1, a2 = scored("E2-A1-D1-s0"), scored("E2-A2-D1-s0")
    lead = pd.to_numeric(a1["lead_months"], errors="coerce")
    order = lead.sort_values(ascending=False, na_position="last").index.tolist()
    piv = cases.pivot(index="hazard", columns="year", values="cases").loc[order]
    share = piv.div(piv.max(axis=1), axis=0).fillna(0)
    totals = piv.sum(axis=1)
    cmap = LinearSegmentedColormap.from_list("cases", ["#FFFFFF", "#D9D9D9", "#7A7A7A"])
    fig, ax = fs.subplots(width=WIDTH, height=2.95)
    years = np.array(piv.columns)
    n = len(order)
    im = ax.pcolormesh(np.append(years, years[-1] + 1), np.arange(n + 1), share.to_numpy(), cmap=cmap, vmin=0, vmax=1,
                       edgecolors="white", linewidth=0.3)
    for i, h in enumerate(order):
        y = i + 0.5
        ref = a1.loc[h, "reference_date"]
        ax.plot([frac_year(ref)] * 2, [i + 0.08, i + 0.92], color=P["ink"], linewidth=1.3, solid_capstyle="butt", zorder=3)
        if pd.notna(a1.loc[h, "first_alert"]):
            doubt = h in DOUBTFUL
            ax.plot(frac_year(a1.loc[h, "first_alert"]), y - 0.12, marker="D", markersize=3.8,
                    color="white" if doubt else COL["term burst"], markeredgecolor=COL["term burst"],
                    markeredgewidth=0.9 if doubt else 0.4, linestyle="none", zorder=4)
        if pd.notna(a2.loc[h, "first_alert"]):
            ax.plot(frac_year(a2.loc[h, "first_alert"]), y + 0.22, marker="^", markersize=4.4, color=P["slate"],
                    markeredgecolor="white", markeredgewidth=0.4, linestyle="none", zorder=4)
        txt = "no alert" if pd.isna(lead.loc[h]) else "%+.0f" % lead.loc[h]
        ax.text(2025.4, y, txt, va="center", ha="left", fontsize=6.8,
                color=COL["term burst"] if (pd.notna(lead.loc[h]) and lead.loc[h] > 0) else P["ink"])
    ax.set_yticks(np.arange(n) + 0.5)
    ax.set_yticklabels(["%s%s (%s)" % (SHORT[h], "*" if h in DOUBTFUL else "", format(int(totals.loc[h]), ",")) for h in order], fontsize=6.8)
    ax.set_ylim(n, 0)
    ax.set_xlim(1997, 2025)
    ax.set_xticks([1997, 2000, 2005, 2010, 2015, 2020, 2024])
    ax.set_xlabel("Treatment year")
    ax.text(2025.2, -0.15, "Lead, mo", ha="left", va="bottom", fontsize=6.8)
    ax.axhline(8, color=P["ink"], linewidth=0.5, linestyle=(0, (2, 2)))
    ax.tick_params(axis="y", length=0)
    for side in ("left",):
        ax.spines[side].set_visible(False)
    handles = [Line2D([], [], marker="D", color=COL["term burst"], linestyle="none", markersize=3.6, label="First term alert"),
               Line2D([], [], marker="D", color="white", markeredgecolor=COL["term burst"], markeredgewidth=0.9, linestyle="none",
                      markersize=3.6, label="Doubtful (*)"),
               Line2D([], [], marker="^", color=P["slate"], linestyle="none", markersize=3.6, label="First code alert"),
               Line2D([], [], marker="|", color=P["ink"], linestyle="none", markersize=6, markeredgewidth=1.3, label="Reference date")]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(-0.25, 1.035), ncol=4, frameon=False, fontsize=6.8,
              handletextpad=0.3, columnspacing=0.9, borderaxespad=0.2)
    cax = fig.add_axes([0.04, 0.035, 0.12, 0.016])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=[0, 1])
    cb.solids.set_rasterized(False)
    cb.ax.tick_params(labelsize=6.5, length=1.5, pad=1)
    cb.set_ticklabels(["0", "peak"])
    cb.outline.set_linewidth(0.4)
    fig.text(0.04, 0.058, "Cases per year", fontsize=6.8, ha="left", va="bottom")
    fig.subplots_adjust(left=0.235, right=0.885, top=0.905, bottom=0.11)
    save(fig, "fig_hazards")


if __name__ == "__main__":
    main()
