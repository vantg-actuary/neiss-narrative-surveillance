"""Semi-synthetic power study (extension X3): how large must a new hazard be for the term detector to alert?

A synthetic hazard is one new term whose monthly cases are Poisson with a mean that rises linearly from 0 to a
plateau over `ramp` months. Cases are assigned to hospitals in proportion to each hospital's real monthly volume.
The detection rule is the planned one, unchanged. The Benjamini-Hochberg threshold of each month is taken from
the real data (largest rejected p value, or q divided by the number of tests when nothing is rejected).

Usage: python inject.py <counts_dir> <out_dir>
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.stats import binom

RECENT, BASE, MIN_BASE, MIN_COUNT, MIN_PSU, RR, Q = 12, 36, 24, 5, 3, 2.0, 0.05
PLATEAUS = [0.5, 1, 2, 5, 10, 20, 50]
RAMPS = [1, 6, 12, 24, 36]
N_STARTS, N_REPS, HORIZON = 20, 20, 60


def bh_cutoff(p, q):
    n = len(p)
    if n == 0:
        return 0.0
    srt = np.sort(p)
    ok = srt <= q * np.arange(1, n + 1) / n
    return float(srt[np.flatnonzero(ok).max()]) if ok.any() else q / n


def monthly_cutoffs(cdir, months):
    docs = pd.read_parquet(cdir / "docs.parquet")
    m = docs["m"].to_numpy()
    X = sparse.load_npz(cdir / "terms_X.npz").tocsc()
    n_months = len(months)
    G = sparse.csr_matrix((np.ones(len(m), dtype=np.int32), (m, np.arange(len(m)))), shape=(n_months, len(m)))
    M = (G @ X.astype(np.int32)).tocsr()
    N = np.bincount(m, minlength=n_months).astype(float)
    cut = np.zeros(n_months)
    for t in range(RECENT + MIN_BASE - 1, n_months):
        r0 = t - RECENT + 1
        b0 = max(0, r0 - BASE)
        rec = np.asarray(M[r0:t + 1].sum(axis=0)).ravel()
        bas = np.asarray(M[b0:r0].sum(axis=0)).ravel()
        cand = rec >= MIN_COUNT
        pi = N[r0:t + 1].sum() / (N[r0:t + 1].sum() + N[b0:r0].sum())
        cut[t] = bh_cutoff(binom.sf(rec[cand] - 1, rec[cand] + bas[cand], pi), Q)
    psu = docs["psu"].astype(str)
    codes, uniques = pd.factorize(psu, use_na_sentinel=False)   # a handful of cases have no hospital code
    P = sparse.csr_matrix((np.ones(len(m)), (m, codes)), shape=(n_months, len(uniques))).toarray()
    return cut, N, P / P.sum(axis=1, keepdims=True)


def simulate(rng, start, plateau, ramp, cut, N, psu_prob):
    n_months = len(N)
    end = min(n_months, start + HORIZON)
    mean = np.zeros(n_months)
    k = np.arange(end - start)
    mean[start:end] = plateau * np.minimum(1.0, (k + 1) / ramp)
    cases = rng.poisson(mean)
    hosp = [rng.choice(psu_prob.shape[1], size=c, p=psu_prob[t]) if c else np.empty(0, dtype=int)
            for t, c in enumerate(cases)]
    cum = np.concatenate([[0], np.cumsum(cases)])
    for t in range(start, end):
        r0 = t - RECENT + 1
        b0 = max(0, r0 - BASE)
        r, b = cum[t + 1] - cum[r0], cum[r0] - cum[b0]
        if r < MIN_COUNT:
            continue
        n_r, n_b = N[r0:t + 1].sum() + r, N[b0:r0].sum() + b
        if (r / n_r) / ((b + 0.5) / n_b) < RR:
            continue
        if binom.sf(r - 1, r + b, n_r / (n_r + n_b)) > cut[t]:
            continue
        if len(np.unique(np.concatenate(hosp[r0:t + 1]))) < MIN_PSU:
            continue
        return t - start, int(cum[t + 1])
    return None, int(cum[end])


def main(counts_dir, out_dir):
    t0 = time.time()
    cdir, out = Path(counts_dir), Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    months = json.loads((cdir / "months.json").read_text())
    cut, N, psu_prob = monthly_cutoffs(cdir, months)
    pd.DataFrame({"month": months, "bh_cutoff": cut}).to_csv(out / "inject_cutoffs.csv", index=False)
    first, last = months.index("2002-01"), months.index("2020-01")
    starts = np.linspace(first, last, N_STARTS).round().astype(int)
    rows = []
    for plateau in PLATEAUS:
        for ramp in RAMPS:
            for si, start in enumerate(starts):
                for rep in range(N_REPS):
                    rng = np.random.default_rng([rep, si, RAMPS.index(ramp), PLATEAUS.index(plateau)])
                    delay, cases = simulate(rng, int(start), plateau, ramp, cut, N, psu_prob)
                    rows.append({"plateau": plateau, "ramp": ramp, "start": months[start], "rep": rep,
                                 "delay_months": delay, "cases_at_alert_or_end": cases, "detected": delay is not None})
    sims = pd.DataFrame(rows)
    sims.to_csv(out / "inject_simulations.csv", index=False)
    g = sims.groupby(["plateau", "ramp"])
    summary = pd.DataFrame({
        "n": g.size(),
        "p_alert_12m": g["delay_months"].apply(lambda d: float((d.notna() & (d <= 12)).mean())),
        "p_alert_24m": g["delay_months"].apply(lambda d: float((d.notna() & (d <= 24)).mean())),
        "p_alert_60m": g["detected"].mean(),
        "median_delay_months": g["delay_months"].median(),
        "median_cases_at_alert": sims[sims["detected"]].groupby(["plateau", "ramp"])["cases_at_alert_or_end"].median(),
    }).reset_index()
    summary.to_csv(out / "inject_summary.csv", index=False)
    (out / "inject_meta.json").write_text(json.dumps({"simulations": int(len(sims)), "horizon_months": HORIZON,
                                                      "seconds": round(time.time() - t0, 1)}))
    print(summary.round(2).to_string())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
