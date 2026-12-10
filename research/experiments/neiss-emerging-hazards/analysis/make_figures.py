"""Figures F1 and F2 of the plan, drawn from the count files and the planned runs' alert files.

F1  cases per year matching each confirmatory hazard, with the reference date and the first term-detector alert
F2  alert groups per calendar year for the term detector, the naive ratio rule and the product-code detector

Colours are slots 1 to 3 of the default categorical palette of the dataviz reference, in fixed order.
Usage: python make_figures.py <experiment_dir> <counts_dir> <reference_dates.csv>
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import sparse

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e6e5e0", "#fcfcfb"
plt.rcParams.update({"font.size": 8, "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                     "ytick.color": MUTED, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE})


def last_attempt(E, run):
    return sorted((E / "runs" / run).glob("a*"))[-1]


def fig_hazards(E, counts, ref_file):
    docs = pd.read_parquet(counts / "docs.parquet")
    H = sparse.load_npz(counts / "hazard_match.npz").tocsc()
    ids = json.loads((counts / "hazard_ids.json").read_text())
    refs = pd.read_csv(ref_file, parse_dates=["reference_date"])
    refs = refs[refs["set"] == "confirmatory"].reset_index(drop=True)
    scored = pd.read_csv(last_attempt(E, "E2-A1-D1-s0") / "hazards_scored.csv", parse_dates=["first_alert"]).set_index("hazard")
    years = np.arange(1997, 2025)
    fig, axes = plt.subplots(5, 4, figsize=(11, 10.5))
    axes = axes.ravel()
    for ax, (_, r) in zip(axes, refs.iterrows()):
        col = np.asarray(H[:, ids.index(r["hazard"])].todense()).ravel().astype(bool)
        per_year = docs.loc[col, "year"].value_counts().reindex(years, fill_value=0)
        ax.bar(years, per_year.to_numpy(), width=0.72, color=BLUE, linewidth=0)
        ref_x = r["reference_date"].year + (r["reference_date"].dayofyear - 1) / 365.0 - 0.5
        ax.axvline(ref_x, color=INK, linewidth=1.2, linestyle=(0, (4, 2)))
        fa = scored.loc[r["hazard"], "first_alert"]
        if pd.notna(fa):
            fx = fa.year + (fa.dayofyear - 1) / 365.0 - 0.5
            ax.plot([fx], [per_year.max() * 1.08 + 0.5], marker="v", markersize=7, color=ORANGE,
                    markeredgecolor=SURFACE, markeredgewidth=1.0, linestyle="none", clip_on=False)
        lead = scored.loc[r["hazard"], "lead_months"]
        note = "no alert" if pd.isna(lead) else ("%+.0f mo" % lead)
        ax.set_title("%s (%s)" % (r["name"], note), fontsize=8, loc="left", color=INK)
        ax.set_xlim(1996.3, 2024.7)
        ax.set_ylim(0, per_year.max() * 1.22 + 1)
        ax.set_xticks([2000, 2010, 2020])
        ax.yaxis.set_major_locator(plt.MaxNLocator(3, integer=True))
        ax.grid(axis="y", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
    for ax in axes[len(refs):]:
        ax.axis("off")
    key = axes[len(refs)]
    key.plot([], [], color=BLUE, linewidth=6, label="cases per year matching the hazard")
    key.plot([], [], color=INK, linewidth=1.2, linestyle=(0, (4, 2)), label="reference date (first document)")
    key.plot([], [], marker="v", markersize=7, color=ORANGE, linestyle="none", label="first term-detector alert")
    key.legend(loc="center left", frameon=False, fontsize=8.5)
    fig.suptitle("Pediatric NEISS cases matching each hazard, 1997-2024. Title: lead of the first alert over the "
                 "reference date in months (negative: after).", fontsize=9.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    for ext in ("pdf", "png"):
        fig.savefig(E / "analysis" / ("fig_F1_hazards." + ext), dpi=160)
    plt.close(fig)


def fig_burden(E):
    arms = [("E2-A1-D1-s0", "Term burst detector (A1)", BLUE), ("E2-A3-D1-s0", "Naive term ratio (A3)", ORANGE),
            ("E2-A2-D1-s0", "Product-code detector (A2)", AQUA)]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.1))
    rows = []
    for ax, (run, label, colour) in zip(axes, arms):
        al = pd.read_csv(last_attempt(E, run) / "alerts.csv")
        per = al.assign(y=al["month"].str[:4].astype(int)).groupby("y")["group"].nunique()
        per = per.reindex(range(2000, 2025), fill_value=0)
        ax.plot(per.index, per.to_numpy(), color=colour, linewidth=2)
        ax.set_title(label, fontsize=9, loc="left", color=INK)
        ax.set_ylim(0, per.max() * 1.15 + 1)
        ax.set_xticks([2000, 2005, 2010, 2015, 2020])
        ax.grid(axis="y", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.set_ylabel("alert groups per year")
        for y, v in per.items():
            rows.append({"arm": label, "year": y, "alert_groups": int(v)})
    fig.suptitle("Alert groups raised per calendar year, 2000-2024 (each panel has its own scale)", fontsize=9.5,
                 x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    for ext in ("pdf", "png"):
        fig.savefig(E / "analysis" / ("fig_F2_burden." + ext), dpi=160)
    plt.close(fig)
    pd.DataFrame(rows).to_csv(E / "analysis" / "fig_F2_burden.csv", index=False)


if __name__ == "__main__":
    E = Path(sys.argv[1])
    fig_hazards(E, Path(sys.argv[2]), sys.argv[3])
    fig_burden(E)
    print("wrote fig_F1_hazards and fig_F2_burden (pdf, png) and fig_F2_burden.csv")
