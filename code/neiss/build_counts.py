"""Turn the pediatric NEISS table into the count structures every detector reads.

Writes to <out_dir>:
  docs.parquet            one row per case: month index, PSU, product codes (narrative order kept)
  months.json             list of month labels (index = month index)
  terms_X.npz             cases x terms, 1 if the narrative contains the unigram or bigram
  terms_vocab.json        term for each column
  codes_X.npz, codes_vocab.json   the same for NEISS product codes
  hazard_match.npz        cases x hazards, 1 if the narrative matches the hazard's regular expression
  hazard_ids.json

Usage: python build_counts.py <neiss_pediatric.parquet> <hazards.json> <out_dir>
"""
import json
import re
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.feature_extraction.text import CountVectorizer

TOKEN = r"[A-Z][A-Z']{2,}"   # alphabetic tokens of 3+ characters; ages such as 13YOM lose their digits
MIN_DF = 5                   # a term seen in fewer than 5 narratives in 28 years can never reach an alert


def main(table, hazard_file, out_dir):
    # the hazard expressions use groups only for alternation
    warnings.filterwarnings("ignore", message="This pattern is interpreted as a regular expression")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(table).sort_values(["date", "case"]).reset_index(drop=True)
    months = sorted(df["month"].unique())
    # every calendar month between first and last must exist, or window arithmetic would be wrong
    full = [str(p) for p in pd.period_range(months[0], months[-1], freq="M")]
    assert months == full, "missing calendar months: %s" % sorted(set(full) - set(months))
    df["m"] = df["month"].map({m: i for i, m in enumerate(months)}).astype(np.int32)
    (out / "months.json").write_text(json.dumps(months))

    vec = CountVectorizer(lowercase=False, token_pattern=TOKEN, ngram_range=(1, 2), binary=True,
                          min_df=MIN_DF, dtype=np.uint8)
    X = vec.fit_transform(df["narrative"]).tocsc()
    sparse.save_npz(out / "terms_X.npz", X)
    (out / "terms_vocab.json").write_text(json.dumps(list(vec.get_feature_names_out())))
    print("terms", X.shape, "nnz", X.nnz, flush=True)

    codes = pd.concat([df[c] for c in ("product_1", "product_2", "product_3")], axis=1)
    rows, cols, vocab = [], [], {}
    for j in range(codes.shape[1]):
        col = pd.to_numeric(codes.iloc[:, j], errors="coerce")
        ok = col.notna() & (col > 0)
        for r, c in zip(np.flatnonzero(ok.to_numpy()), col[ok].astype(int).to_numpy()):
            rows.append(r)
            cols.append(vocab.setdefault(str(c), len(vocab)))
    C = sparse.csc_matrix((np.ones(len(rows), dtype=np.uint8), (rows, cols)), shape=(len(df), len(vocab)))
    C.data[:] = 1   # a case listing the same code twice still counts once
    sparse.save_npz(out / "codes_X.npz", C)
    (out / "codes_vocab.json").write_text(json.dumps(list(vocab)))
    print("codes", C.shape, flush=True)

    hazards = json.loads(Path(hazard_file).read_text(encoding="utf-8"))["hazards"]
    H = np.zeros((len(df), len(hazards)), dtype=bool)
    for k, h in enumerate(hazards):
        hit = df["narrative"].str.contains(h["narrative_regex"], flags=re.I, regex=True)
        if h.get("narrative_exclude_regex"):
            hit &= ~df["narrative"].str.contains(h["narrative_exclude_regex"], flags=re.I, regex=True)
        H[:, k] = hit.to_numpy()
        print(h["id"], h["name"], int(hit.sum()), flush=True)
    sparse.save_npz(out / "hazard_match.npz", sparse.csc_matrix(H))
    (out / "hazard_ids.json").write_text(json.dumps([h["id"] for h in hazards]))
    df[["case", "m", "year", "psu", "weight"]].to_parquet(out / "docs.parquet", index=False)


if __name__ == "__main__":
    main(*sys.argv[1:4])
