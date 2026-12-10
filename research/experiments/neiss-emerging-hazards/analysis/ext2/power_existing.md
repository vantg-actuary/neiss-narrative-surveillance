# Y5. Power on existing words (exploratory)

Files: `power_existing_sims.csv`, `power_existing_summary.csv`, `power_existing_overall.csv`, `power_existing_terms.csv`, `power_existing_meta.json`. 50 terms from a pool of 45288 with at least 100 cases; 23 (term, start) pairs skipped because lambda = 0. Ratio 1 is the real data (the term's own background alerts).

## Probability of an alert within 12 months of the start

| Decile | Median baseline cases per year | ratio 1 | ratio 1.5 | ratio 2 | ratio 3 | ratio 5 |
|---|---|---|---|---|---|---|
| 1 | 3.7 | 0.06 | 0.09 | 0.16 | 0.49 | 0.91 |
| 2 | 4.3 | 0.05 | 0.10 | 0.20 | 0.52 | 0.85 |
| 3 | 5.3 | 0.04 | 0.12 | 0.28 | 0.72 | 0.94 |
| 4 | 6.3 | 0.03 | 0.11 | 0.27 | 0.72 | 0.96 |
| 5 | 7.7 | 0.02 | 0.15 | 0.40 | 0.85 | 0.99 |
| 6 | 10.7 | 0.02 | 0.15 | 0.49 | 0.95 | 1.00 |
| 7 | 15.0 | 0.10 | 0.21 | 0.50 | 0.92 | 0.99 |
| 8 | 21.3 | 0.12 | 0.25 | 0.50 | 0.77 | 0.81 |
| 9 | 42.7 | 0.03 | 0.13 | 0.62 | 1.00 | 1.00 |
| 10 | 88.0 | 0.06 | 0.12 | 0.65 | 1.00 | 1.00 |
| all | 9.0 | 0.05 | 0.14 | 0.41 | 0.80 | 0.95 |

## Probability of an alert within 24 months

| Decile | ratio 1 | ratio 1.5 | ratio 2 | ratio 3 | ratio 5 |
|---|---|---|---|---|---|
| 1 | 0.10 | 0.15 | 0.28 | 0.69 | 0.97 |
| 2 | 0.08 | 0.17 | 0.31 | 0.70 | 0.89 |
| 3 | 0.11 | 0.24 | 0.46 | 0.86 | 0.97 |
| 4 | 0.05 | 0.18 | 0.41 | 0.85 | 0.98 |
| 5 | 0.03 | 0.27 | 0.58 | 0.94 | 1.00 |
| 6 | 0.04 | 0.27 | 0.67 | 1.00 | 1.00 |
| 7 | 0.13 | 0.32 | 0.67 | 0.96 | 1.00 |
| 8 | 0.17 | 0.34 | 0.60 | 0.79 | 0.84 |
| 9 | 0.05 | 0.18 | 0.71 | 1.00 | 1.00 |
| 10 | 0.09 | 0.16 | 0.68 | 1.00 | 1.00 |
| all | 0.08 | 0.23 | 0.54 | 0.88 | 0.97 |
