# Y0. Reconciliation of alert-group counts (descriptive)

Source: `data/neiss/ext/alert_groups.parquet` (the alert groups of run E2-A1-D1-s0). A group is counted once even when it matches two hazards.

| Window | Alert groups | Positive groups (X1 label) | Confirmatory-matched | H08-matched | H13-matched | H16-matched |
|---|---|---|---|---|---|---|
| 1999-12 to 2024-12 (all evaluated months) | 26479 | 309 | 166 | 117 | 48 | 0 |
| 1999-12 only | 93 | 1 | 0 | 1 | 0 | 0 |
| 2000-01 to 2024-12 | 26386 | 308 | 166 | 116 | 48 | 0 |

Positive groups (label 1) that match no confirmatory hazard (only H08 or H13): 143.
Positive groups that match a confirmatory hazard: 166. Groups matching both a confirmatory hazard and H08 or H13: 18.
Share positive over all evaluated months: 0.0117; over 2000-2024: 0.0117.

## Feature values in groups matched to a confirmatory hazard and in all other groups

| Feature | Median, matched | Median, other | Mean, matched | Mean, other |
|---|---|---|---|---|
| months_since_first_seen | 22.5 | 162 | 73 | 163 |
| n_terms | 2 | 1 | 98.5 | 2.43 |
| log_rr_max | 3.13 | 1.61 | 2.78 | 1.77 |
| n_psu_max | 11.5 | 6 | 20.4 | 8.36 |
| code_entropy | 0.851 | 1.79 | 1.45 | 1.74 |
| code_top_share | 0.671 | 0.286 | 0.607 | 0.391 |
| age_mean | 7.49 | 7.9 | 7.05 | 7.87 |
| neg_log10_p_min | 3.51 | 2.83 | 27 | 4.41 |
