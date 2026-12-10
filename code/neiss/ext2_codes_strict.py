"""Y4, post-hoc sensitivity (see execution.md): product-code detectors rescored with a stricter matching rule.

Planned rule: hazard cases in the code's 12-month window >= 25% of max(excess, 1).
Strict rule (post hoc): excess >= 1 case, hazard cases >= 25% of the excess, and hazard cases >= 5.
Detectors: EARS C1, C2, C3 and CUSUM on product codes (ext2_surveillance.detect) and the planned burst
product-code detector (alerts of run E2-A2-D1-s0). The planned rule is recomputed as a check.

Usage: python ext2_codes_strict.py
"""
import json

import numpy as np
import pandas as pd
from scipy import sparse

from ext2_common import COUNTS, OUT, load_refs, names, run_dir
from ext2_surveillance import BASE, METHODS, RECENT, detect, month_end


def main():
    refs = load_refs()
    months = json.loads((COUNTS / "months.json").read_text())
    hazard_ids = json.loads((COUNTS / "hazard_ids.json").read_text())
    m = pd.read_parquet(COUNTS / "docs.parquet", columns=["m"])["m"].to_numpy()
    n_months = len(months)
    X = sparse.load_npz(COUNTS / "codes_X.npz").tocsr()
    vocab = json.loads((COUNTS / "codes_vocab.json").read_text())
    col = {v: j for j, v in enumerate(vocab)}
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
    detectors = {meth + ", product codes": al[al["method"] == meth][["t", "u"]] for meth in METHODS}
    a2 = pd.read_csv(run_dir("E2-A2-D1-s0") / "alerts.csv")
    a2["u"] = a2["unit"].astype(str).map(col)
    detectors["burst, product codes (planned)"] = a2[["t", "u"]]
    rows = []
    for name, a in detectors.items():
        t, u = a["t"].to_numpy(int), a["u"].to_numpy(int)
        r0 = t - RECENT + 1
        b0 = np.maximum(0, r0 - BASE)
        rec, bas = CM[t + 1, u] - CM[r0, u], CM[r0, u] - CM[b0, u]
        expected = (Nc[t + 1] - Nc[r0]) * bas / np.maximum(Nc[r0] - Nc[b0], 1)
        excess = rec - expected
        for rule in ("planned", "strict (post hoc)"):
            flagged, m12, any_, leads = [], 0, 0, []
            for _, r in refs.iterrows():
                hz = HM[r["hazard"]][t + 1, u] - HM[r["hazard"]][r0, u]
                ok = hz / np.maximum(excess, 1.0) >= 0.25 if rule == "planned" else (excess >= 1) & (hz >= 0.25 * excess) & (hz >= 5)
                if ok.any():
                    any_ += 1
                    first = month_end(months[int(t[ok].min())])
                    lead = (r["reference_date"] - first).days / 30.44
                    if lead > 0:
                        flagged.append(r["hazard"])
                        leads.append(lead)
                    m12 += lead >= 12
            rows.append({"detector": name, "rule": rule, "any": any_, "flagged": len(flagged), "m12": int(m12),
                         "median_lead": round(float(np.median(leads)), 1) if leads else None, "flagged_hazards": names(flagged)})
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "codes_strict.csv", index=False)
    lines = ["# Y4, post hoc: product-code detectors under a stricter matching rule", "",
             "Rule written in execution.md before this was computed. Planned rule: hazard cases in the 12-month window at least 25% of the code's excess, floored at 1. Strict: excess at least 1 case, hazard cases at least 25% of it and at least 5. File: `codes_strict.csv`. Groups per year are unchanged by the rule (`surveillance.md`).", "",
             "| Detector | Rule | Any | Flagged | 12+ | Median lead | Flagged hazards |", "|---|---|---|---|---|---|---|"]
    for _, r in res.iterrows():
        lines.append("| %s | %s | %d | %d | %d | %s | %s |" % (r.detector, r.rule, r["any"], r.flagged, r.m12, r.median_lead, r.flagged_hazards))
    (OUT / "codes_strict.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
