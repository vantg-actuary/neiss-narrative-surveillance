"""Shared paths, house style and role colours for the paper's figures.

LNCS text width is 4.8 in; full-width figures are drawn at 4.8 in and included at \\textwidth, so the 7 to 8 pt
text inside stays 7 to 8 pt on the page. Every number is read from the analysis folders.
"""
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import os
STYLE_DIR = Path(os.environ.get("FIGSTYLE_DIR", Path(__file__).resolve().parents[2] / "figstyle"))  # folder holding figstyle.py (house plotting style)
sys.path.insert(0, str(STYLE_DIR))
import figstyle as fs  # noqa: E402

HERE = Path(__file__).resolve().parent
FIG = HERE.parent
STUDY = FIG.parents[1]
EXP = STUDY / "research" / "experiments" / "neiss-emerging-hazards"
A = EXP / "analysis"
EXT = A / "ext"
EXT2 = A / "ext2"
WIDTH = 4.8
P = fs.PALETTE
# One role per arm, the same in every figure.
COL = {
    "term burst": P["main"],          # the paper's monitor
    "gb forward": P["main"],          # the learned ranking of its alerts
    "lr forward": P["lilac"],
    "p value": P["slate"],            # the statistical ranking (baseline)
    "product codes": P["ink"],
    "ears": P["neutral"],
    "cusum": P["neutral"],
    "consolidation": P["teal"],
    "lsa": P["coral"],
}
SHORT = {"H01": "Water beads", "H02": "Magnet sets", "H03": "Hoverboards", "H04": "Fidget spinners",
         "H05": "Laundry pods", "H06": "Trampoline parks", "H07": "Wheeled shoes", "H09": "Electric scooters",
         "H10": "E-cigarettes", "H11": "Cannabis edibles", "H12": "Melatonin", "H14": "Gel blasters",
         "H15": "Hand sanitizer", "H17": "Electric bicycles", "H18": "Drones", "H19": "Caster boards",
         "H20": "Inclined sleepers"}


def style(size=7.5):
    fs.apply_house_style(font_size=size)


def r2(v):
    """Two decimals, rounded half up from the printed value (so 0.885 shows as 0.89, as in the text)."""
    return str(Decimal(repr(float(v))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def save(fig, name, tight=False):
    """Title Case pass, then PDF and PNG; tight_layout only when asked (manual layouts keep their geometry)."""
    for ax in fig.get_axes():
        fs.apply_title_case(ax)
    if tight:
        fig.tight_layout(pad=0.3)
    for ext in ("pdf", "png"):
        fig.savefig(FIG / ("%s.%s" % (name, ext)), dpi=300, bbox_inches=fs.matplotlib.transforms.Bbox([[0, 0], fig.get_size_inches()]))
    fs.plt.close(fig)
EXT3 = A / "ext3"


def fmt_prob(v):
    """Two decimals rounded half up; '>0.99' inside (0.99, 1) and '<0.01' inside (0, 0.01) (protocol addendum 3)."""
    v = float(v)
    if 0.99 < v < 1:
        return ">0.99"
    if 0 < v < 0.01:
        return "<0.01"
    return r2(v)
