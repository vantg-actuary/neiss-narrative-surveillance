"""Z0 (descriptive audits) and Z1 (paired tests within the ingestion class), addendum 3 of extension_protocol.md.

Writes analysis/ext3/: group_sizes.md/.csv, panel_denominators.json, codes_per_hazard.csv, ingestion_tests.md/.csv.
Usage: python ext3_audit.py
"""
import json

import numpy as np
import pandas as pd
from scipy import sparse

from ext2_common import (COUNTS, OUT3, TEST_BUDGETS, holm, load_groups, load_refs, names, per_hazard_from_run,
                         run_dir, sign_test, topk)
from ext2_surveillance import BASE, METHODS, RECENT, detect, month_end

ING = ["H01", "H02", "H05", "H10", "H11", "H12", "H15"]
YEARS = 301 / 12.0


def code_flags():
    """Per hazard: first matching alert date and lead of each product-code detector under the planned and strict rules."""
    refs = load_refs()
    months = json.loads((COUNTS / "months.json").read_text())
    hazard_ids = json.loads((COUNTS / "hazard_ids.json").read_text())
    m = pd.read_parquet(COUNTS / "docs.parquet", columns=["m"])["m"].to_numpy()
    n_months = len(months)
    X = sparse.load_npz(COUNTS / "codes_X.npz").tocsr()
    col = {v: j for j, v in enumerate(json.loads((COUNTS / "codes_vocab.json").read_text()))}
    H = sparse.load_npz(COUNTS / "hazard_match.npz").tocsc()
    G = sparse.csr_matrix((np.ones(len(m)), (m, np.arange(len(m)))), shape=(n_months, len(m)))
    M = (G @ X).toarray().astype(np.float32)
    N = np.bincount(m, minlength=n_months).astype(float)
    CM = np.vstack([np.zeros((1, M.shape[1])), np.cumsum(M, axis=0, dtype=np.float64)])
    Nc = np.concatenate([[0], np.cumsum(N)])
    HM = {}
    for k, h in enumerate(hazard_ids):
        rows = H[:, k].indices
        Gh = sparse.csr_matrix((np.ones(len(rows)), (m[rows], np.arange(len(rows)))), shape=(n_months, len(rows)))
        HM[h] = np.vstack([np.zeros((1, M.shape[1])), np.cumsum((Gh @ X[rows]).toarray(), axis=0)])
    al = detect(M, months)
    dets = {meth + ", product codes": al[al["method"] == meth][["t", "u"]] for meth in METHODS}
    a2 = pd.read_csv(run_dir("E2-A2-D1-s0") / "alerts.csv")
    a2["u"] = a2["unit"].astype(str).map(col)
    dets["burst, product codes"] = a2[["t", "u"]]
    rows = []
    for name, a in dets.items():
        t, u = a["t"].to_numpy(int), a["u"].to_numpy(int)
        r0 = t - RECENT + 1
        b0 = np.maximum(0, r0 - BASE)
        rec, bas = CM[t + 1, u] - CM[r0, u], CM[r0, u] - CM[b0, u]
        excess = rec - (Nc[t + 1] - Nc[r0]) * bas / np.maximum(Nc[r0] - Nc[b0], 1)
        for rule in ("planned", "strict"):
            for _, r in refs.iterrows():
                hz = HM[r["hazard"]][t + 1, u] - HM[r["hazard"]][r0, u]
                ok = hz / np.maximum(excess, 1.0) >= 0.25 if rule == "planned" else (excess >= 1) & (hz >= 0.25 * excess) & (hz >= 5)
                lead = np.nan
                if ok.any():
                    lead = (r["reference_date"] - month_end(months[int(t[ok].min())])).days / 30.44
                rows.append({"detector": name, "rule": rule, "hazard": r["hazard"], "lead": lead,
                             "flagged": bool(lead > 0) if not np.isnan(lead) else False})
    return pd.DataFrame(rows)


def main():
    OUT3.mkdir(parents=True, exist_ok=True)
    g, refs = load_groups(), load_refs()
    conf = set(refs["hazard"])
    is_conf = g["hazard_list"].apply(lambda xs: any(h in conf for h in xs))
    lines = ["# Z0. Alert-group size audit (descriptive)", "", "Source: `data/neiss/ext/alert_groups.parquet` and the X1 scores.", "",
             "| Groups | n | median terms | 90th pct | max | >=20 terms | >=50 terms |", "|---|---|---|---|---|---|---|"]
    for name, mask in (("all", np.ones(len(g), bool)), ("matching a confirmatory hazard", is_conf.to_numpy()),
                       ("X1 positives", (g["label"] == 1).to_numpy())):
        s = g.loc[mask, "n_terms"]
        lines.append("| %s | %d | %.0f | %.0f | %d | %d | %d |" % (name, len(s), s.median(), s.quantile(0.9), s.max(),
                                                                (s >= 20).sum(), (s >= 50).sum()))
    al = pd.read_csv(run_dir("E2-A1-D1-s0") / "alerts.csv")
    al["hl"] = al["hazards"].fillna("").apply(lambda x: [h for h in x.split(";") if h])
    early = []
    for _, r in refs.iterrows():
        mine = g[g["hazard_list"].apply(lambda xs: r["hazard"] in xs) & (g["alert_date"] < r["reference_date"])]
        if not len(mine):
            continue
        f = mine.sort_values("t").iloc[0]
        top_alert = al[(al["month"] == f["month"]) & (al["unit"] == f["top_term"])]
        top_match = bool(len(top_alert)) and r["hazard"] in top_alert.iloc[0]["hl"]
        early.append({"hazard": r["hazard"], "month": f["month"], "terms_in_group": int(f["n_terms"]), "top_term": f["top_term"],
                      "top_term_matches": top_match})
    early = pd.DataFrame(early)
    early.to_csv(OUT3 / "early_groups.csv", index=False)
    lines += ["", "## First early matching group of each hazard flagged before reference", "",
              "| Hazard | Month | Terms in group | Top term | Top term matches |", "|---|---|---|---|---|"]
    for _, r in early.iterrows():
        lines.append("| %s | %s | %d | %s | %s |" % (r.hazard, r.month, r.terms_in_group, r.top_term, "yes" if r.top_term_matches else "no"))
    lines += ["", "## Terms read per year", "", "| Reading | Groups per year | Terms per year |", "|---|---|---|"]
    lines.append("| every group | %.1f | %.1f |" % (len(g) / YEARS, g["n_terms"].sum() / YEARS))
    for name, col in (("p value", "neg_log10_p_min"), ("GB forward", "forward_gbm")):
        for k in TEST_BUDGETS:
            keep = topk(g, g[col], k)
            lines.append("| %s, K=%d | %.1f | %.1f |" % (name, k, keep.sum() / YEARS, g.loc[keep, "n_terms"].sum() / YEARS))
    sizes = pd.DataFrame({"n_terms": g["n_terms"], "confirmatory_match": is_conf, "label": g["label"]})
    sizes.to_csv(OUT3 / "group_sizes.csv", index=False)

    docs = pd.read_parquet(COUNTS / "docs.parquet", columns=["psu", "year"])
    yrs = docs.groupby("psu")["year"].nunique()
    full = yrs[yrs == docs["year"].nunique()].index
    pan = {"hospitals_all_years": int(len(full)), "hospitals_total": int(len(yrs)),
           "share_of_cases": round(float(docs["psu"].isin(full).mean()), 4), "years": int(docs["year"].nunique())}
    (OUT3 / "panel_denominators.json").write_text(json.dumps(pan, indent=1))
    lines += ["", "Stable panel: %d of %d hospitals report cases in all %d years; they hold %.1f%% of cases (`panel_denominators.json`)." % (
        pan["hospitals_all_years"], pan["hospitals_total"], pan["years"], 100 * pan["share_of_cases"])]
    (OUT3 / "group_sizes.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))

    cf = code_flags()
    cf.to_csv(OUT3 / "codes_per_hazard.csv", index=False)
    terms = per_hazard_from_run("E2-A1-D1-s0")["flagged"]
    tests, summ = [], []
    for setname, hs in (("ingestion (7)", ING), ("ingestion without H02 (6)", [h for h in ING if h != "H02"])):
        A = terms.loc[hs]
        for (det, rule), d in cf.groupby(["detector", "rule"], sort=False):
            if det.startswith("burst") and rule == "strict":
                continue
            B = d.set_index("hazard")["flagged"].loc[hs]
            n10, n01, p, pmin = sign_test(A, B)
            tests.append({"set": setname, "comparison": "terms vs %s (%s rule)" % (det, rule), "terms": int(A.sum()), "codes": int(B.sum()),
                          "terms_only": names(A.index[A & ~B]), "codes_only": names(A.index[~A & B]), "p": p, "p_min": pmin})
    for t, q in zip(tests, holm([t["p"] for t in tests])):
        t["p_holm"] = q
    tests = pd.DataFrame(tests)
    tests.to_csv(OUT3 / "ingestion_tests.csv", index=False)
    lines = ["# Z1. Terms vs product-code detectors within the ingestion class (exploratory)", "",
             "Exact two-sided sign test on discordant hazards; Holm over all 18 tests. Per-hazard code flags and leads: `codes_per_hazard.csv`.", "",
             "| Hazard set | Comparison | Terms | Codes | Terms only | Codes only | p | min p | Holm p |", "|---|---|---|---|---|---|---|---|---|"]
    for _, r in tests.iterrows():
        lines.append("| %s | %s | %d | %d | %s | %s | %.3f | %.3f | %.3f |" % (r.set, r.comparison, r.terms, r.codes, r.terms_only or "none",
                                                                       r.codes_only or "none", r.p, r.p_min, r.p_holm))
    lines += ["", "## Leads (months) of the code detectors for flagged hazards, strict rule", ""]
    for det, d in cf[(cf.rule == "strict") & cf.flagged].groupby("detector"):
        lines.append("- %s: %s; median %.1f" % (det, ", ".join("%s %+.1f" % (h, l) for h, l in zip(d.hazard, d.lead)), d["lead"].median()))
    (OUT3 / "ingestion_tests.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
