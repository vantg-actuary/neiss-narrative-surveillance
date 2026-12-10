"""Write the fixed thresholds the claims are stated against (arm B0) as a metrics file.

They come from the idea card and claims.csv; nothing is computed. Usage: python bounds.py <run_dir>
"""
import json
import sys
from pathlib import Path

BOUNDS = {"test/recall_12m": 0.50, "test/recall_before": 0.25, "test/alert_groups_per_year": 10,
          "test/alert_groups_per_year_against": 50, "test/n_detected_before": 3}
Path(sys.argv[1], "metrics.json").write_text(json.dumps(BOUNDS, indent=1))
print(json.dumps(BOUNDS))
