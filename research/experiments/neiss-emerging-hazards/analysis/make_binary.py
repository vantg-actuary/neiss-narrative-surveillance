"""Write hazards_binary.csv (0/1 columns) next to each run's hazards_scored.csv.

The analysis tool needs numeric per-item scores; the detector wrote True/False. Nothing recorded by the run
is changed: the new file is derived from hazards_scored.csv. Usage: python make_binary.py <experiment_dir>
"""
import sys
from pathlib import Path

import pandas as pd

for f in sorted(Path(sys.argv[1], "runs").glob("*/a*/hazards_scored.csv")):
    d = pd.read_csv(f)
    out = d[["hazard"]].copy()
    for c in ("detected_any", "detected_before", "detected_12m"):
        out[c] = d[c].astype(bool).astype(int)
    out.to_csv(f.with_name("hazards_binary.csv"), index=False)
    print(f.parent.parent.name, f.parent.name, int(out["detected_before"].sum()), "of", len(out))
