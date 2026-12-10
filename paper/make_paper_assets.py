"""Build the paper's figures (sized for the LNCS text width) and references.bib.

Figures are drawn from the same count files and run records as the analysis figures.
references.bib is generated from refs_raw.json (Crossref and PubMed responses saved by fetch_refs.py).

Usage: python make_paper_assets.py <experiment_dir> <counts_dir> <reference_dates.csv>
"""
import json
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import sparse

HERE = Path(__file__).parent
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e2e1dc"
plt.rcParams.update({"font.size": 6.5, "font.family": "serif", "axes.edgecolor": MUTED, "axes.linewidth": 0.5,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "text.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "xtick.major.width": 0.5,
                     "ytick.major.width": 0.5, "xtick.major.size": 2, "ytick.major.size": 2, "pdf.fonttype": 42})
WIDTH = 4.8   # inches: the LNCS text width is 122 mm
SHORT = {"H01": "water beads", "H02": "magnet sets", "H03": "hoverboards", "H04": "fidget spinners",
         "H05": "laundry pods", "H06": "trampoline parks", "H07": "wheeled shoes", "H09": "electric scooters",
         "H10": "e-cigarettes", "H11": "cannabis edibles", "H12": "melatonin", "H14": "gel blasters",
         "H15": "hand sanitizer", "H17": "electric bicycles", "H18": "drones", "H19": "caster boards",
         "H20": "inclined sleepers"}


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
    fig, axes = plt.subplots(6, 3, figsize=(WIDTH, 4.5))
    axes = axes.ravel()
    for ax, (_, r) in zip(axes, refs.iterrows()):
        col = np.asarray(H[:, ids.index(r["hazard"])].todense()).ravel().astype(bool)
        per_year = docs.loc[col, "year"].value_counts().reindex(years, fill_value=0)
        ax.bar(years, per_year.to_numpy(), width=0.7, color=BLUE, linewidth=0)
        ref_x = r["reference_date"].year + (r["reference_date"].dayofyear - 1) / 365.0 - 0.5
        ax.axvline(ref_x, color=INK, linewidth=0.8, linestyle=(0, (3, 2)))
        fa = scored.loc[r["hazard"], "first_alert"]
        if pd.notna(fa):
            fx = fa.year + (fa.dayofyear - 1) / 365.0 - 0.5
            ax.plot([fx], [per_year.max() * 1.1 + 0.5], marker="v", markersize=4.5, color=ORANGE,
                    markeredgecolor="white", markeredgewidth=0.5, linestyle="none", clip_on=False)
        lead = scored.loc[r["hazard"], "lead_months"]
        note = "no alert" if pd.isna(lead) else ("%+.0f mo" % lead)
        ax.set_title("%s %s, %s" % (r["hazard"], SHORT[r["hazard"]], note), fontsize=6.2, loc="left", pad=3)
        ax.set_xlim(1996.3, 2024.7)
        ax.set_ylim(0, per_year.max() * 1.25 + 1)
        ax.set_xticks([2000, 2010, 2020])
        ax.yaxis.set_major_locator(plt.MaxNLocator(3, integer=True))
    key = axes[len(refs)]
    key.axis("off")
    key.plot([], [], color=BLUE, linewidth=4, label="matching cases per year")
    key.plot([], [], color=INK, linewidth=0.8, linestyle=(0, (3, 2)), label="reference date")
    key.plot([], [], marker="v", markersize=4.5, color=ORANGE, linestyle="none", label="first term alert")
    key.legend(loc="center left", frameon=False, fontsize=6.5, handlelength=1.6)
    fig.tight_layout(h_pad=0.9, w_pad=0.8)
    fig.savefig(HERE / "fig_hazards.pdf")
    plt.close(fig)


def fig_burden(E):
    arms = [("E2-A1-D1-s0", "Term burst detector", BLUE), ("E2-A3-D1-s0", "Naive term ratio", ORANGE),
            ("E2-A2-D1-s0", "Product-code detector", AQUA)]
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 1.55))
    for ax, (run, label, colour) in zip(axes, arms):
        al = pd.read_csv(last_attempt(E, run) / "alerts.csv")
        per = al.assign(y=al["month"].str[:4].astype(int)).groupby("y")["group"].nunique().reindex(range(2000, 2025), fill_value=0)
        ax.plot(per.index, per.to_numpy(), color=colour, linewidth=1.2)
        ax.set_title(label, fontsize=6.8, loc="left", pad=3)
        ax.set_ylim(0, per.max() * 1.15 + 1)
        ax.set_xticks([2000, 2010, 2020])
        ax.yaxis.set_major_locator(plt.MaxNLocator(4, integer=True))
    axes[0].set_ylabel("alert groups per year")
    fig.tight_layout(w_pad=1.0)
    fig.savefig(HERE / "fig_burden.pdf")
    plt.close(fig)


def clean(text):
    """Make a Crossref or PubMed string safe for BibTeX: entities, Unicode dashes and typographic quotes."""
    text = re.sub(r"</?i>", "", text)   # Crossref marks italics with HTML tags
    text = text.replace("&amp;", "&").replace("&", chr(92) + "&")
    # code points: minus sign, en dash, em dash, right and left single quotes, left and right double quotes
    for code, plain in ((0x2010, "-"), (0x2212, "--"), (0x2013, "--"), (0x2014, "--"), (0x2019, chr(39)), (0x2018, chr(39)),
                        (0x201C, "``"), (0x201D, chr(39) * 2)):
        text = text.replace(chr(code), plain)
    return text


def bibtex():
    raw = json.loads((HERE / "refs_raw.json").read_text(encoding="utf-8"))
    out = []
    for key, r in raw.items():
        assert r["found"], key
        title = clean(r["title"] or "").rstrip(".")
        title = title.replace(" - ", "--")   # one separator style in MMWR titles (PubMed uses both)
        if title.isupper():
            title = title.capitalize()
        container = clean(r.get("container") or "")
        if r.get("pmid"):
            authors = "{Centers for Disease Control and Prevention}"
        else:
            authors = " and ".join("%s, %s" % (f.title() if f.isupper() else f, g) if g else "{%s}" % f for f, g in r["authors"])
        fields = [("author", authors), ("title", "{%s}" % title), ("year", str(r["year"]))]
        kind = "article"
        if key == "frye1994":
            kind = "incollection"
            fields += [("booktitle", container), ("publisher", "ASTM International")]   # Crossref appends the postal address
        elif key == "wang2020":
            # Published at NeurIPS 2020 (proceedings page and OpenAlex W3101045333, checked 2026-10-23); no DOI exists,
            # so the arXiv DataCite record supplies the authors and title and the venue fields are set here.
            kind = "inproceedings"
            fields += [("booktitle", "Advances in Neural Information Processing Systems"), ("volume", "33"),
                       ("pages", "5776--5788")]   # proceedings page: paper/2020/hash/3f5ee243547dee91fbd053c1c4a845aa
            r = dict(r, doi=None)
        elif key == "sapkota2026":
            kind = "misc"
            fields[0] = ("author", "Sapkota, Sujan")   # Crossref stores the family name in lower case
            fields += [("howpublished", "Research Square preprint, version 1")]
        elif key in ("kleinberg2002", "goldberg2020", "bhat2017", "nanda2025", "reimers2019"):
            kind = "inproceedings"
            fields += [("booktitle", container)]
        else:
            fields += [("journal", container)]
        for name in ("volume", "issue", "page"):
            v = r.get(name)
            if v:
                fields.append(({"issue": "number", "page": "pages"}.get(name, name), str(v).replace("-", "--") if name == "page" else str(v)))
        if r.get("doi"):
            fields.append(("doi", r["doi"]))
        if r.get("pmid"):
            fields.append(("note", "PMID: " + r["pmid"]))
        out.append("@%s{%s,\n%s\n}\n" % (kind, key, ",\n".join("  %s = {%s}" % (k, v) for k, v in fields if v)))
    (HERE / "references.bib").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    E = Path(sys.argv[1])
    fig_hazards(E, Path(sys.argv[2]), sys.argv[3])
    fig_burden(E)
    bibtex()
    print("wrote fig_hazards.pdf, fig_burden.pdf, references.bib")
