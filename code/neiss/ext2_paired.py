"""Y1: paired statistics for the ranking comparison of Fig. 2 (exploratory).

For each pair of methods at K = 1, 2, 5 groups read per month: the discordant hazards, an exact sign test,
Holm correction across the 15 comparisons of each family ("flagged", "12+"), and a paired bootstrap over hazards.
Also writes the per-hazard indicators that every later analysis reuses (per_hazard_rankings.csv).

Usage: python ext2_paired.py
"""
import pandas as pd

from ext2_common import (BUDGETS, OUT, TEST_BUDGETS, holm, load_groups, load_refs, names, paired_bootstrap,
                         per_hazard, per_hazard_from_run, sign_test, topk)

RANKINGS = {"p value": "neg_log10_p_min", "GB forward": "forward_gbm", "LR forward": "forward_logit"}
PAIRS = [("GB forward", "p value"), ("LR forward", "p value"), ("GB forward", "LR forward"),
         ("GB forward", "product codes"), ("p value", "product codes")]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    g, refs = load_groups(), load_refs()
    codes = per_hazard_from_run("E2-A2-D1-s0")
    long = []
    for name, col in RANKINGS.items():
        for k in BUDGETS:
            ph = per_hazard(g[topk(g, g[col], k)], refs)
            for h, r in ph.iterrows():
                long.append({"ranking": name, "K": k, "hazard": h, "flagged": r["flagged"], "m12": r["m12"], "lead": r["lead"]})
    for k in BUDGETS:
        for h, r in codes.iterrows():
            long.append({"ranking": "product codes", "K": k, "hazard": h, "flagged": r["flagged"], "m12": r["m12"], "lead": r["lead"]})
    long = pd.DataFrame(long)
    long.to_csv(OUT / "per_hazard_rankings.csv", index=False)
    # check: totals must equal the X1 budget table
    tot = long.groupby(["ranking", "K"])["flagged"].sum().unstack()
    print(tot)

    rows = []
    for measure in ("flagged", "m12"):
        fam = []
        for k in TEST_BUDGETS:
            for a, b in PAIRS:
                A = long[(long.ranking == a) & (long.K == k)].set_index("hazard")[measure]
                B = long[(long.ranking == b) & (long.K == k)].set_index("hazard")[measure].reindex(A.index)
                n10, n01, p, pmin = sign_test(A, B)
                lo, hi = paired_bootstrap(A.to_numpy(), B.to_numpy())
                fam.append({"measure": measure, "K": k, "a": a, "b": b, "a_count": int(A.sum()), "b_count": int(B.sum()),
                            "a_only": n10, "b_only": n01, "a_only_hazards": names(A.index[A & ~B]),
                            "b_only_hazards": names(A.index[~A & B]), "p_sign": p, "p_min_attainable": pmin,
                            "diff_share": (A.mean() - B.mean()), "boot_lo": lo, "boot_hi": hi})
        adj = holm([r["p_sign"] for r in fam])
        for r, q in zip(fam, adj):
            r["p_holm"] = q
        rows += fam
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "paired_tests.csv", index=False)
    lines = ["# Y1. Paired comparisons of rankings (exploratory)", "",
             "Per hazard indicators: `per_hazard_rankings.csv`. Tests: `paired_tests.csv`. Exact two-sided sign test on discordant hazards; Holm over the 15 tests of each measure; paired bootstrap over the 17 hazards (10,000 resamples, seed 0). With d discordant hazards the smallest attainable p is 2 x 0.5^d.", ""]
    for measure, title in (("flagged", "Flagged before reference"), ("m12", "Flagged 12 or more months before")):
        lines += ["## " + title, "", "| K | A | B | A | B | A only | B only | p | min p | Holm p | diff (95% bootstrap) |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
        for _, r in res[res.measure == measure].iterrows():
            lines.append("| %d | %s | %s | %d | %d | %s | %s | %.3f | %.3f | %.3f | %+.2f (%+.2f to %+.2f) |" % (
                r.K, r.a, r.b, r.a_count, r.b_count, "%d: %s" % (r.a_only, r.a_only_hazards) if r.a_only else "0",
                "%d: %s" % (r.b_only, r.b_only_hazards) if r.b_only else "0", r.p_sign, r.p_min_attainable, r.p_holm,
                r.diff_share, r.boot_lo, r.boot_hi))
        lines.append("")
    (OUT / "paired_tests.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
