"""Z3: the Y5 existing-word power arm with 20 terms per decile (addendum 3), plus bootstrap intervals over terms.

Fixed in extension_protocol.md, addendum 2. 50 real terms (5 per decile of total cases among terms with at least
100 cases, numpy seed 0). For each term and each of 20 start months s (2002-01 to 2020-01), lambda = the term's mean
monthly cases over the 36 months before s (pairs with lambda = 0 skipped). From s, for 60 months, extra cases per
month are Poisson((ratio - 1) * lambda), placed in hospitals by real volume, added to the real cases. Ratios
1 (null arm: real data only), 1.5, 2, 3, 5; 20 replicates. Detection: the planned term rule with the month's
Benjamini-Hochberg cutoff from the real run (analysis/ext/inject_cutoffs.csv), started fresh at s.

Usage: python ext2_power_existing.py
"""
import json
import time

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.stats import binom

from ext2_common import COUNTS, EXT, OUT3 as OUT, fmt_prob

RECENT, BASE, MIN_COUNT, MIN_PSU, RR = 12, 36, 5, 3, 2.0
RATIOS = [1.0, 1.5, 2.0, 3.0, 5.0]
N_STARTS, N_REPS, HORIZON, MIN_TOTAL, PER_DECILE = 20, 20, 60, 100, 20


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    months = json.loads((COUNTS / "months.json").read_text())
    n_months = len(months)
    docs = pd.read_parquet(COUNTS / "docs.parquet", columns=["m", "psu"])
    m = docs["m"].to_numpy()
    psu_code, psu_uniques = pd.factorize(docs["psu"].astype(str), use_na_sentinel=False)
    N = np.bincount(m, minlength=n_months).astype(float)
    P = sparse.csr_matrix((np.ones(len(m)), (m, psu_code)), shape=(n_months, len(psu_uniques))).toarray()
    psu_prob = P / P.sum(axis=1, keepdims=True)
    cut = pd.read_csv(EXT / "inject_cutoffs.csv")["bh_cutoff"].to_numpy()
    X = sparse.load_npz(COUNTS / "terms_X.npz").tocsc()
    vocab = json.loads((COUNTS / "terms_vocab.json").read_text())
    totals = np.diff(X.indptr)
    pool = np.flatnonzero(totals >= MIN_TOTAL)
    dec = pd.qcut(totals[pool], 10, labels=False, duplicates="drop")
    rng0 = np.random.default_rng(0)
    chosen = []
    for d in range(10):
        members = pool[dec == d]
        for j in rng0.choice(members, size=PER_DECILE, replace=False):
            chosen.append((d + 1, int(j)))
    first, last = months.index("2002-01"), months.index("2020-01")
    starts = np.linspace(first, last, N_STARTS).round().astype(int)
    rows, skipped = [], 0
    term_rows = []
    for ti, (decile, j) in enumerate(chosen):
        idx = X.indices[X.indptr[j]:X.indptr[j + 1]]
        y = np.bincount(m[idx], minlength=n_months).astype(float)
        by_month = [psu_code[idx[m[idx] == t]] for t in range(n_months)]
        term_rows.append({"decile": decile, "term": vocab[j], "total_cases": int(totals[j]), "cases_per_year": round(totals[j] / 28, 1)})
        for si, s in enumerate(starts):
            lam = y[s - BASE:s].mean()
            if lam == 0:
                skipped += 1
                continue
            end = min(n_months, s + HORIZON)
            for ri, ratio in enumerate(RATIOS):
                reps = 1 if ratio == 1.0 else N_REPS
                for rep in range(reps):
                    rng = np.random.default_rng([ti, si, ri, rep])
                    extra = np.zeros(n_months)
                    if ratio > 1:
                        extra[s:end] = rng.poisson((ratio - 1) * lam, size=end - s)
                    hosp = {t: rng.choice(len(psu_uniques), size=int(extra[t]), p=psu_prob[t]) for t in range(s, end) if extra[t] > 0}
                    yy = y + extra
                    Cy = np.concatenate([[0], np.cumsum(yy)])
                    Ce = np.concatenate([[0], np.cumsum(extra)])
                    Nc = np.concatenate([[0], np.cumsum(N)])
                    delay = None
                    for t in range(s, end):
                        r0 = t - RECENT + 1
                        b0 = max(0, r0 - BASE)
                        r, b = Cy[t + 1] - Cy[r0], Cy[r0] - Cy[b0]
                        if r < MIN_COUNT:
                            continue
                        n_r = Nc[t + 1] - Nc[r0] + Ce[t + 1] - Ce[r0]
                        n_b = Nc[r0] - Nc[b0] + Ce[r0] - Ce[b0]
                        if (r / n_r) / ((b + 0.5) / n_b) < RR:
                            continue
                        if binom.sf(r - 1, r + b, n_r / (n_r + n_b)) > cut[t]:
                            continue
                        hs = [by_month[x] for x in range(r0, t + 1)] + [hosp[x] for x in range(r0, t + 1) if x in hosp]
                        if len(np.unique(np.concatenate(hs))) < MIN_PSU:
                            continue
                        delay = t - s
                        break
                    rows.append({"decile": decile, "term": vocab[j], "start": months[s], "ratio": ratio, "rep": rep,
                                 "lambda_per_month": lam, "weight": N_REPS if ratio == 1.0 else 1, "delay_months": delay,
                                 "horizon": end - s})
        print(ti + 1, vocab[j], "%.0f s" % (time.time() - t0), flush=True)
    sims = pd.DataFrame(rows)
    sims.to_csv(OUT / "power_existing_sims.csv", index=False)
    pd.DataFrame(term_rows).to_csv(OUT / "power_existing_terms.csv", index=False)

    def summ(d):
        w = d["weight"]
        a12 = (d["delay_months"].notna() & (d["delay_months"] <= 12)).astype(float)
        a24 = (d["delay_months"].notna() & (d["delay_months"] <= 24)).astype(float)
        det = d[d["delay_months"].notna()]
        return pd.Series({"pairs": int(d.groupby(["term", "start"]).ngroups), "sims": int(w.sum()),
                          "p_alert_12m": float(np.average(a12, weights=w)), "p_alert_24m": float(np.average(a24, weights=w)),
                          "median_delay_months": float(np.median(np.repeat(det["delay_months"], det["weight"]))) if len(det) else np.nan,
                          "median_baseline_cases_per_year": float(12 * d.drop_duplicates(["term", "start"])["lambda_per_month"].median())})
    by_dec = sims.groupby(["ratio", "decile"]).apply(summ, include_groups=False).reset_index()
    overall = sims.groupby("ratio").apply(summ, include_groups=False).reset_index()
    by_dec.to_csv(OUT / "power_existing_summary.csv", index=False)
    overall.to_csv(OUT / "power_existing_overall.csv", index=False)
    meta = {"terms": len(chosen), "pool_terms": int(len(pool)), "starts": N_STARTS, "replicates": N_REPS,
            "skipped_pairs_lambda_zero": skipped, "simulations": int(sims["weight"].sum()), "seconds": round(time.time() - t0, 1)}
    (OUT / "power_existing_meta.json").write_text(json.dumps(meta, indent=1))
    # 95% percentile bootstrap over terms (simulations of one term are not independent), and Wilson over simulations
    from statsmodels.stats.proportion import proportion_confint
    sims["a12"] = (sims["delay_months"].notna() & (sims["delay_months"] <= 12)).astype(float)
    per_term = sims.groupby(["ratio", "decile", "term"]).apply(
        lambda d: pd.Series({"x": float((d["a12"] * d["weight"]).sum()), "n": float(d["weight"].sum())}), include_groups=False).reset_index()
    rng = np.random.default_rng(0)
    ci_rows = []
    for keys, d in list(per_term.groupby(["ratio", "decile"])) + [((r, "all"), per_term[per_term.ratio == r]) for r in RATIOS]:
        x, n = d["x"].to_numpy(), d["n"].to_numpy()
        idx = rng.integers(0, len(d), size=(2000, len(d)))
        boots = x[idx].sum(axis=1) / n[idx].sum(axis=1)
        wl, wh = proportion_confint(int(round(x.sum())), int(n.sum()), method="wilson")
        ci_rows.append({"ratio": keys[0], "decile": keys[1], "terms": int(len(d)), "p_alert_12m": x.sum() / n.sum(),
                        "boot_lo": float(np.percentile(boots, 2.5)), "boot_hi": float(np.percentile(boots, 97.5)),
                        "wilson_lo": wl, "wilson_hi": wh})
    ci = pd.DataFrame(ci_rows)
    ci.to_csv(OUT / "power_existing_intervals.csv", index=False)
    p12 = by_dec.pivot(index="decile", columns="ratio", values="p_alert_12m")
    p24 = by_dec.pivot(index="decile", columns="ratio", values="p_alert_24m")
    base = by_dec[by_dec.ratio == 1.0].set_index("decile")["median_baseline_cases_per_year"]
    lines = ["# Z3. Power on existing words, 20 terms per decile (exploratory)", "",
             "Probabilities: two decimals rounded half up; '>0.99' and '<0.01' for values strictly inside (0.99, 1) and (0, 0.01). Intervals: `power_existing_intervals.csv` (bootstrap over terms; Wilson over simulations).", "",
             "## Overall, probability of an alert within 12 months with 95% bootstrap interval over terms", "",
             "| Ratio | p | interval |", "|---|---|---|"]
    for _, r in ci[ci.decile == "all"].iterrows():
        lines.append("| %g | %s | %s to %s |" % (r.ratio, fmt_prob(r.p_alert_12m), fmt_prob(r.boot_lo), fmt_prob(r.boot_hi)))
    lines += [""]
    lines += ["# Detail (as in Y5)", "",
             "Files: `power_existing_sims.csv`, `power_existing_summary.csv`, `power_existing_overall.csv`, `power_existing_terms.csv`, `power_existing_meta.json`. %d terms from a pool of %d with at least 100 cases; %d (term, start) pairs skipped because lambda = 0. Ratio 1 is the real data (the term's own background alerts)." % (
                 len(chosen), len(pool), skipped), "",
             "## Probability of an alert within 12 months of the start", "",
             "| Decile | Median baseline cases per year | " + " | ".join("ratio %g" % r for r in RATIOS) + " |", "|---|---|" + "---|" * len(RATIOS)]
    for d in p12.index:
        lines.append("| %d | %.1f | %s |" % (d, base.loc[d], " | ".join(fmt_prob(p12.loc[d, r]) for r in RATIOS)))
    lines.append("| all | %.1f | %s |" % (overall.set_index("ratio").loc[1.0, "median_baseline_cases_per_year"],
                                         " | ".join(fmt_prob(overall.set_index("ratio").loc[r, "p_alert_12m"]) for r in RATIOS)))
    lines += ["", "## Probability of an alert within 24 months", "", "| Decile | " + " | ".join("ratio %g" % r for r in RATIOS) + " |", "|---|" + "---|" * len(RATIOS)]
    for d in p24.index:
        lines.append("| %d | %s |" % (d, " | ".join(fmt_prob(p24.loc[d, r]) for r in RATIOS)))
    lines.append("| all | %s |" % " | ".join(fmt_prob(overall.set_index("ratio").loc[r, "p_alert_24m"]) for r in RATIOS))
    (OUT / "power_existing.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(meta)


if __name__ == "__main__":
    main()
