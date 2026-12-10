"""Encode every NEISS pediatric narrative with a frozen pretrained sentence encoder (runs on a Kaggle GPU).

Input : /kaggle/input/neiss-pediatric-narratives/narratives.parquet (one column, row order = count files)
Output: embeddings.f16.npy (rows x 384, float16, L2-normalised), env.json
The encoder is not fine-tuned. Narratives are encoded in order of length for speed and written back in row order.
"""
import glob
import hashlib
import json
import platform
import time

import numpy as np
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
t0 = time.time()
path = glob.glob("/kaggle/input/**/narratives.parquet", recursive=True)[0]
texts = pd.read_parquet(path)["narrative"].fillna("").tolist()
n = len(texts)
device = "cuda" if torch.cuda.is_available() else "cpu"
model = SentenceTransformer(MODEL, device=device)
if device == "cuda":
    model.half()
order = np.argsort([len(t) for t in texts])
out = np.lib.format.open_memmap("embeddings.f16.npy", mode="w+", dtype=np.float16, shape=(n, 384))
step = 200_000
for start in range(0, n, step):
    idx = order[start:start + step]
    emb = model.encode([texts[i] for i in idx], batch_size=1024, show_progress_bar=False,
                       normalize_embeddings=True, convert_to_numpy=True)
    out[idx] = emb.astype(np.float16)
    print(start + len(idx), "of", n, round(time.time() - t0), "s", flush=True)
out.flush()
check = np.asarray(out[:1000], dtype=np.float32)
env = {"model": MODEL, "rows": n, "dim": 384, "device": device,
       "gpu": torch.cuda.get_device_name(0) if device == "cuda" else None,
       "torch": torch.__version__, "python": platform.python_version(),
       "seconds": round(time.time() - t0, 1), "half_precision": device == "cuda",
       "mean_norm_first_1000": float(np.linalg.norm(check, axis=1).mean()),
       "input_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest()}
json.dump(env, open("env.json", "w"), indent=1)
print(json.dumps(env))
