"""Shared helpers for the robustness analyses (extension protocol, addendum 2, Y0 to Y9).

Paths are relative to the study folder (01_NEISS). Every function here reproduces a rule already used in X1:
reading the top K alert groups of a month, and scoring the kept groups against the 17 confirmatory hazards.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "research" / "experiments" / "neiss-emerging-hazards"
EXT = EXP / "analysis" / "ext"
OUT = EXP / "analysis" / "ext2"
DATA_EXT = ROOT / "data" / "neiss" / "ext"
COUNTS = ROOT / "data" / "neiss" / "counts"
TABLE = ROOT / "data" / "neiss" / "table" / "neiss_pediatric.parquet"
REFS = ROOT / "data" / "neiss" / "reference" / "reference_dates.csv"
BUDGETS = [1, 2, 3, 5, 10, 20, 50]
TEST_BUDGETS = [1, 2, 5]
SHORT = {"H01": "water beads", "H02": "magnet sets", "H03": "hoverboards", "H04": "fidget spinners",
         "H05": "laundry pods", "H06": "trampoline parks", "H07": "wheeled shoes", "H09": "electric scooters",
         "H10": "e-cigarettes", "H11": "cannabis edibles", "H12": "melatonin", "H14": "gel blasters",
         "H15": "hand sanitizer", "H17": "electric bicycles", "H18": "drones", "H19": "caster boards",
         "H20": "inclined sleepers"}


def run_dir(run):
    """Last attempt folder of a planned run."""
    return sorted((EXP / "runs" / run).glob("a*"))[-1]


def load_refs(confirmatory=True):
    refs = pd.read_csv(REFS, parse_dates=["reference_date"])
    refs = refs[refs["reference_date"].notna()]
    return refs[refs["set"] == "confirmatory"].reset_index(drop=True) if confirmatory else refs


def load_groups():
    """X1 alert groups with the X1 scores attached (forward GB and LR, p value)."""
    g = pd.read_parquet(DATA_EXT / "alert_groups.parquet")
    s = pd.read_parquet(EXT / "base_scores.parquet")
    g = g.merge(s, on=["month", "group"], how="left", validate="one_to_one")
    g["year"] = g["month"].str[:4].astype(int)
    g["hazard_list"] = g["hazards"].fillna("").apply(lambda x: [h for h in x.split(";") if h])
    g["alert_date"] = pd.to_datetime(g["alert_date"])
    return g


def topk(df, score, k):
    """Boolean mask of the top k groups of each month by `score` (ties: more recent cases first), as in X1."""
    ranked = df.assign(_s=np.asarray(score, dtype=float)).sort_values(
        ["month", "_s", "recent_max"], ascending=[True, False, False])
    rank = ranked.groupby("month").cumcount() + 1
    keep = pd.Series(False, index=df.index)
    keep.loc[rank.index[rank.to_numpy() <= k]] = True
    return keep.to_numpy()


def per_hazard(kept, refs):
    """For each confirmatory hazard: first kept matching alert date, lead in months, flagged, flagged 12+."""
    rows = []
    for _, r in refs.iterrows():
        mine = kept[kept["hazard_list"].apply(lambda xs: r["hazard"] in xs)]
        first = mine["alert_date"].min() if len(mine) else pd.NaT
        lead = (r["reference_date"] - first).days / 30.44 if pd.notna(first) else np.nan
        rows.append({"hazard": r["hazard"], "first_alert": first, "lead": lead,
                     "flagged": bool(pd.notna(lead) and lead > 0), "m12": bool(pd.notna(lead) and lead >= 12)})
    return pd.DataFrame(rows).set_index("hazard")


def per_hazard_from_run(run):
    """Per-hazard indicators of a planned run (hazards_scored.csv)."""
    h = pd.read_csv(run_dir(run) / "hazards_scored.csv").set_index("hazard")
    lead = pd.to_numeric(h["lead_months"], errors="coerce")
    return pd.DataFrame({"first_alert": pd.to_datetime(h["first_alert"], errors="coerce"), "lead": lead,
                         "flagged": h["detected_before"].astype(bool), "m12": h["detected_12m"].astype(bool)})


def sign_test(a, b):
    """Exact two-sided sign test on discordant pairs of two boolean vectors (aligned by hazard)."""
    a, b = np.asarray(a, bool), np.asarray(b, bool)
    n10, n01 = int((a & ~b).sum()), int((~a & b).sum())
    d = n10 + n01
    p = 1.0 if d == 0 else float(binomtest(n10, d, 0.5, alternative="two-sided").pvalue)
    p_min = 1.0 if d == 0 else min(1.0, 2 * 0.5 ** d)
    return n10, n01, p, p_min


def paired_bootstrap(a, b, n_boot=10000, seed=0):
    """Percentile 95% interval of mean(a) - mean(b) over hazards resampled with replacement."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(n_boot, len(a)))
    diff = a[idx].mean(axis=1) - b[idx].mean(axis=1)
    return float(np.percentile(diff, 2.5)), float(np.percentile(diff, 97.5))


def holm(pvals):
    """Holm step-down adjusted p values."""
    p = np.asarray(pvals, float)
    order = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    running = 0.0
    for i, j in enumerate(order):
        running = max(running, (m - i) * p[j])
        adj[j] = min(1.0, running)
    return adj


def clopper_pearson(x, n):
    from scipy.stats import beta
    lo = 0.0 if x == 0 else float(beta.ppf(0.025, x, n - x + 1))
    hi = 1.0 if x == n else float(beta.ppf(0.975, x + 1, n - x))
    return lo, hi


def summarise(ph):
    """flagged, 12+ and median lead (among flagged) of a per-hazard frame."""
    leads = ph.loc[ph["flagged"], "lead"]
    return {"flagged": int(ph["flagged"].sum()), "m12": int(ph["m12"].sum()),
            "median_lead": round(float(leads.median()), 1) if len(leads) else None, "n": int(len(ph))}


def names(hazards):
    return ", ".join(SHORT.get(h, h) for h in hazards)
OUT3 = EXP / "analysis" / "ext3"


def fmt_prob(v):
    """Two decimals rounded half up; '>0.99' for values in (0.99, 1) and '<0.01' for values in (0, 0.01) (addendum 3)."""
    from decimal import ROUND_HALF_UP, Decimal
    v = float(v)
    if 0.99 < v < 1:
        return ">0.99"
    if 0 < v < 0.01:
        return "<0.01"
    return str(Decimal(repr(v)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
