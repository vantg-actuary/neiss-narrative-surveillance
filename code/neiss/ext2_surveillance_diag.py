"""Y4 diagnostic: what the first matched product-code alerts of the EARS and CUSUM detectors rest on.

For each hazard flagged before reference by a code detector: the code, the month, the cases of the code in the
12-month window, its baseline expectation, the excess (floored at 1 by the planned rule), and the hazard-matched
cases in the window. Written after the Y4 results were seen (see execution.md).

Usage: python ext2_surveillance_diag.py
"""
import json

import numpy as np
import pandas as pd
from scipy import sparse

from ext2_common import COUNTS, OUT, load_refs
from ext2_surveillance import BASE, FIRST_T, METHODS, RECENT, detect, month_end


def main():
    refs = load_refs().set_index("hazard")
    months = json.loads((COUNTS / "months.json").read_text())
    hazard_ids = json.loads((COUNTS / "hazard_ids.json").read_text())
    m = pd.read_parquet(COUNTS / "docs.parquet", columns=["m"])["m"].to_numpy()
    n_months = len(months)
    X = sparse.load_npz(COUNTS / "codes_X.npz").tocsr()
    vocab = json.loads((COUNTS / "codes_vocab.json").read_text())
    H = sparse.load_npz(COUNTS / "hazard_match.npz").tocsc()
    G = sparse.csr_matrix((np.ones(len(m)), (m, np.arange(len(m)))), shape=(n_months, len(m)))
    M = (G @ X).toarray().astype(np.float32)
    N = np.bincount(m, minlength=n_months).astype(float)
    al = detect(M, months)
    CM = np.vstack([np.zeros((1, M.shape[1])), np.cumsum(M, axis=0, dtype=np.float64)])
    Nc = np.concatenate([[0], np.cumsum(N)])
    HM = {}
    for k, h in enumerate(hazard_ids):
        rows = H[:, k].indices
        Gh = sparse.csr_matrix((np.ones(len(rows)), (m[rows], np.arange(len(rows)))), shape=(n_months, len(rows)))
        HM[h] = np.vstack([np.zeros((1, M.shape[1])), np.cumsum((Gh @ X[rows]).toarray(), axis=0)])
    out = []
    for meth in METHODS:
        a = al[al["method"] == meth]
        for h, r in refs.iterrows():
            for _, row in a.sort_values("t").iterrows():
                t, u = int(row["t"]), int(row["u"])
                r0 = t - RECENT + 1
                b0 = max(0, r0 - BASE)
                rec, bas = CM[t + 1, u] - CM[r0, u], CM[r0, u] - CM[b0, u]
                expected = (Nc[t + 1] - Nc[r0]) * bas / max(Nc[r0] - Nc[b0], 1)
                hz = HM[h][t + 1, u] - HM[h][r0, u]
                if hz / max(rec - expected, 1.0) >= 0.25:
                    date = month_end(months[t])
                    lead = (r["reference_date"] - date).days / 30.44
                    out.append({"detector": meth + ", product codes", "hazard": h, "month": months[t], "code": vocab[u],
                                "lead": round(lead, 1), "code_cases_12m": int(rec), "expected_12m": round(expected, 1),
                                "excess_12m": round(rec - expected, 1), "hazard_cases_12m": int(hz),
                                "excess_floored": bool(rec - expected < 1), "hazard_cases_in_alert_month": int(HM[h][t + 1, u] - HM[h][t, u]),
                                "code_cases_in_alert_month": int(M[t, u])})
                    break
    res = pd.DataFrame(out)
    res.to_csv(OUT / "surveillance_diag.csv", index=False)
    fl = res[res["lead"] > 0]
    lines = ["# Y4 diagnostic: first matched product-code alerts of EARS and CUSUM (post hoc)", "",
             "Written after the Y4 results were read. File: `surveillance_diag.csv`. One row per detector and hazard: the first alert that the planned code matching rule (hazard cases at least 25% of the code's 12-month excess, the excess floored at 1 case) attributes to the hazard.", "",
             "| Detector | Hazard | Month | Code | Lead | Code cases, 12 mo | Expected | Excess | Hazard cases, 12 mo | Hazard cases, alert month | Code cases, alert month |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in res.iterrows():
        lines.append("| %s | %s | %s | %s | %+.1f | %d | %.1f | %+.1f | %d | %d | %d |" % (
            r.detector, r.hazard, r.month, r.code, r.lead, r.code_cases_12m, r.expected_12m, r.excess_12m, r.hazard_cases_12m,
            r.hazard_cases_in_alert_month, r.code_cases_in_alert_month))
    lines += ["", "Among first matches dated before reference: %d; with a 12-month excess below 1 case (so the floor applies): %d; with at most 2 hazard-matched cases in the 12-month window: %d." % (
        len(fl), int(fl["excess_floored"].sum()), int((fl["hazard_cases_12m"] <= 2).sum()))]
    (OUT / "surveillance_diag.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
