# Z3. Power on existing words, 20 terms per decile (exploratory)

Probabilities: two decimals rounded half up; '>0.99' and '<0.01' for values strictly inside (0.99, 1) and (0, 0.01). Intervals: `power_existing_intervals.csv` (bootstrap over terms; Wilson over simulations).

## Overall, probability of an alert within 12 months with 95% bootstrap interval over terms

| Ratio | p | interval |
|---|---|---|
| 1 | 0.08 | 0.07 to 0.10 |
| 1.5 | 0.17 | 0.16 to 0.19 |
| 2 | 0.41 | 0.38 to 0.43 |
| 3 | 0.79 | 0.76 to 0.82 |
| 5 | 0.94 | 0.92 to 0.96 |

# Detail (as in Y5)

Files: `power_existing_sims.csv`, `power_existing_summary.csv`, `power_existing_overall.csv`, `power_existing_terms.csv`, `power_existing_meta.json`. 200 terms from a pool of 45288 with at least 100 cases; 79 (term, start) pairs skipped because lambda = 0. Ratio 1 is the real data (the term's own background alerts).

## Probability of an alert within 12 months of the start

| Decile | Median baseline cases per year | ratio 1 | ratio 1.5 | ratio 2 | ratio 3 | ratio 5 |
|---|---|---|---|---|---|---|
| 1 | 3.3 | 0.04 | 0.09 | 0.17 | 0.45 | 0.82 |
| 2 | 3.3 | 0.09 | 0.13 | 0.21 | 0.48 | 0.81 |
| 3 | 5.0 | 0.08 | 0.12 | 0.27 | 0.68 | 0.94 |
| 4 | 6.0 | 0.05 | 0.15 | 0.33 | 0.75 | 0.96 |
| 5 | 6.8 | 0.08 | 0.18 | 0.36 | 0.75 | 0.92 |
| 6 | 9.0 | 0.08 | 0.18 | 0.44 | 0.88 | 0.99 |
| 7 | 14.0 | 0.11 | 0.26 | 0.54 | 0.93 | >0.99 |
| 8 | 22.0 | 0.13 | 0.24 | 0.57 | 0.96 | 0.98 |
| 9 | 35.7 | 0.11 | 0.23 | 0.60 | 0.99 | >0.99 |
| 10 | 118.8 | 0.07 | 0.15 | 0.56 | 0.98 | >0.99 |
| all | 8.3 | 0.08 | 0.17 | 0.41 | 0.79 | 0.94 |

## Probability of an alert within 24 months

| Decile | ratio 1 | ratio 1.5 | ratio 2 | ratio 3 | ratio 5 |
|---|---|---|---|---|---|
| 1 | 0.08 | 0.16 | 0.28 | 0.62 | 0.90 |
| 2 | 0.13 | 0.20 | 0.33 | 0.64 | 0.89 |
| 3 | 0.12 | 0.21 | 0.41 | 0.82 | 0.97 |
| 4 | 0.08 | 0.23 | 0.49 | 0.88 | 0.98 |
| 5 | 0.13 | 0.28 | 0.52 | 0.86 | 0.94 |
| 6 | 0.12 | 0.29 | 0.63 | 0.96 | >0.99 |
| 7 | 0.18 | 0.39 | 0.70 | 0.97 | >0.99 |
| 8 | 0.18 | 0.35 | 0.70 | 0.98 | 0.99 |
| 9 | 0.16 | 0.31 | 0.70 | >0.99 | 1.00 |
| 10 | 0.11 | 0.20 | 0.60 | 0.99 | >0.99 |
| all | 0.13 | 0.26 | 0.54 | 0.87 | 0.97 |
