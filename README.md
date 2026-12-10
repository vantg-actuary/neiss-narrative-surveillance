# Would Emergency Department Narratives Have Warned of New Pediatric Product Hazards?

Code, hazard reference set and analysis outputs for the paper

> T.-M. Nguyen, K. Vu, G. V. To, D. Q. Nguyen, P.-D. Nguyen, K.-P. Thai. *Would Emergency Department Narratives Have Warned of New Pediatric Product Hazards? A 28-Year Retrospective Evaluation.* TAIMMA 2027 (Springer CCIS).

The study replays a term-burst monitor over the free-text narratives of the National Electronic Injury Surveillance System (NEISS), 1997-2024, and asks whether it would have flagged 17 documented pediatric product hazards before their first recall or publication, at what reading cost, and compared with the coded product field.

## Contents

| Path | What it holds |
|---|---|
| `supplement/S1_hazards_reference_dates.csv` | One row per hazard: matching expression, queries, reference date, source document, reason for the date |
| `supplement/S2_rules_and_windows.md` | Detector settings, decision rules R1-R4, silence windows, matching and alert dating |
| `code/neiss/` | Data preparation, detector, ranking and all analysis scripts |
| `data/neiss/reference/` | Reference-date candidates and the chosen dates, with the download log of the source queries |
| `data/neiss/raw/download_log.tsv` | URL, size and SHA-256 of every NEISS annual file used |
| `data/neiss/table/etl_report.csv` | Per-year row counts and quality checks of the pediatric table |
| `research/experiments/neiss-emerging-hazards/` | Run outputs (`runs/`), per-run metrics (`results.csv`), arms and claims, and every analysis output (`analysis/`, `analysis/ext*/`) |
| `paper/` | LaTeX source of the paper, figures and the scripts that draw them |
| `requirements.lock.txt` | Exact Python package versions |

## Data

NEISS public-use files are released by the U.S. Consumer Product Safety Commission without personal identifiers. They are not redistributed here; `data/neiss/raw/download_log.tsv` lists each file with its URL and SHA-256 so the same files can be obtained and checked.

## Reproducing

Python 3.13; `pip install -r requirements.lock.txt`.

```
python code/neiss/etl.py data/neiss/raw data/neiss/table     # pediatric table
python code/neiss/check_table.py
python code/neiss/build_counts.py                             # monthly term, code and hazard counts
python code/neiss/run_detector.py --help                      # one call per arm in arms.csv
python research/experiments/neiss-emerging-hazards/analysis/plan_rules.py
```

The extension analyses are `code/neiss/ext*.py`; each writes its outputs and a Markdown summary into the matching `analysis/ext*/` folder. The sentence embeddings use `sentence-transformers/all-MiniLM-L6-v2` (`code/neiss/kaggle_embed/embed.py`, run on a GPU).

## Ethics

Secondary analysis of public, de-identified data; no contact with patients and no ethics review required.

## License

Code: MIT (see `LICENSE`). Paper text and figures: copyright of the authors and the publisher.
