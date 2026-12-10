"""Text features of alert groups from narrative embeddings (extension X2).

Two commands:
  lsa      fit a latent semantic analysis encoder on the narratives of 1997-1999 only and encode all narratives
           (the hindsight control: this encoder cannot know any later product)
  features compute, for every alert group, the cohesion of its cases and the novelty of its cases relative to
           earlier cases with the same product code, from any row-aligned embedding file

Usage:
  python text_features.py lsa <table.parquet> <counts_dir> <out.npy>
  python text_features.py features <embeddings.npy> <ext_dir> <counts_dir> <table.parquet> <prefix>
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RECENT, BASE, MIN_CODE_CASES = 12, 36, 20
TOKEN = r"[A-Z][A-Z']{2,}"


def lsa(table, counts_dir, out_file):
    from sklearn.decomposition import TruncatedSVD
    from sklearn.feature_extraction.text import TfidfVectorizer
    tab = pd.read_parquet(table, columns=["date", "case", "narrative"]).sort_values(["date", "case"]).reset_index(drop=True)
    docs = pd.read_parquet(Path(counts_dir) / "docs.parquet", columns=["case", "year"])
    assert (tab["case"].to_numpy() == docs["case"].to_numpy()).all()
    early = (docs["year"] <= 1999).to_numpy()
    vec = TfidfVectorizer(lowercase=False, token_pattern=TOKEN, ngram_range=(1, 2), min_df=5, sublinear_tf=True)
    A = vec.fit_transform(tab["narrative"][early])
    svd = TruncatedSVD(n_components=128, random_state=0).fit(A)
    out = np.lib.format.open_memmap(out_file, mode="w+", dtype=np.float16, shape=(len(tab), 128))
    step = 250_000
    for s in range(0, len(tab), step):
        Z = svd.transform(vec.transform(tab["narrative"].iloc[s:s + step]))
        norm = np.linalg.norm(Z, axis=1, keepdims=True)
        out[s:s + step] = (Z / np.where(norm > 0, norm, 1.0)).astype(np.float16)
        print(s + step, flush=True)
    out.flush()
    print("fitted on", int(early.sum()), "narratives of 1997-1999; vocabulary", len(vec.vocabulary_),
          "; explained variance", round(float(svd.explained_variance_ratio_.sum()), 3))


def features(emb_file, ext_dir, counts_dir, table, prefix):
    ext, cdir = Path(ext_dir), Path(counts_dir)
    E = np.load(emb_file, mmap_mode="r")
    groups = pd.read_parquet(ext / "alert_groups.parquet", columns=["month", "group", "t", "top_code"])
    z = np.load(ext / "alert_group_cases.npz")
    rows, offsets = z["rows"], z["offsets"]
    docs = pd.read_parquet(cdir / "docs.parquet", columns=["case", "m"])
    tab = pd.read_parquet(table, columns=["date", "case", "product_1"]).sort_values(["date", "case"]).reset_index(drop=True)
    assert (tab["case"].to_numpy() == docs["case"].to_numpy()).all() and len(tab) == E.shape[0]
    m = docs["m"].to_numpy()
    code_id, code_names = pd.factorize(tab["product_1"].astype(str))
    code_index = {c: i for i, c in enumerate(code_names)}
    n_months = int(m.max()) + 1
    dim = E.shape[1]
    # monthly sums of embeddings per product code, then cumulative over months for window sums
    S = np.zeros((n_months + 1, len(code_names), dim), dtype=np.float32)
    C = np.zeros((n_months + 1, len(code_names)), dtype=np.int64)
    starts = np.searchsorted(m, np.arange(n_months), side="left")
    ends = np.searchsorted(m, np.arange(n_months), side="right")
    for t in range(n_months):
        block = np.asarray(E[starts[t]:ends[t]], dtype=np.float32)
        ids = code_id[starts[t]:ends[t]]
        np.add.at(S[t + 1], ids, block)
        C[t + 1] = np.bincount(ids, minlength=len(code_names))
    np.cumsum(S, axis=0, out=S)
    np.cumsum(C, axis=0, out=C)
    cohesion, novelty = np.zeros(len(groups)), np.full(len(groups), np.nan)
    for i, (t, top_code) in enumerate(zip(groups["t"].to_numpy(), groups["top_code"].to_numpy())):
        idx = np.sort(rows[offsets[i]:offsets[i + 1]])
        V = np.asarray(E[idx], dtype=np.float32)
        centre = V.mean(axis=0)
        cn = np.linalg.norm(centre)
        if cn == 0:
            continue
        centre /= cn
        cohesion[i] = float((V @ centre).mean())
        r0 = t - RECENT + 1
        b0 = max(0, r0 - BASE)
        k = code_index.get(str(top_code))
        if k is not None and C[r0, k] - C[b0, k] >= MIN_CODE_CASES:
            ref = S[r0, k] - S[b0, k]
            novelty[i] = 1.0 - float(ref @ centre / np.linalg.norm(ref))
    out = groups[["month", "group"]].copy()
    out[prefix + "_cohesion"] = cohesion
    out[prefix + "_code_novelty"] = novelty
    # where the product code has too few earlier cases, use the median of that month's alert groups
    med = out.groupby("month")[prefix + "_code_novelty"].transform("median")
    out[prefix + "_code_novelty"] = out[prefix + "_code_novelty"].fillna(med).fillna(out[prefix + "_code_novelty"].median())
    out.to_parquet(ext / ("text_features_%s.parquet" % prefix), index=False)
    print(prefix, "features for", len(out), "groups; code novelty missing before filling:", int(np.isnan(novelty).sum()),
          "; mean cohesion", round(float(cohesion.mean()), 3))


if __name__ == "__main__":
    if sys.argv[1] == "lsa":
        lsa(*sys.argv[2:5])
    else:
        features(*sys.argv[2:7])
