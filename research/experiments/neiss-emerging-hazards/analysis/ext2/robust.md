# Y3. Robustness of the forward GB ranker (exploratory)

Files: `robust_budget.csv`, `robust_tests.csv`, `robust_meta.json`. p-value ranking for reference: flagged 2, 3, 3, 3, 4, 6, 7 at K = 1, 2, 3, 5, 10, 20, 50 (X1).

| Variant | First model year | Forward AP | Flagged at K = 1, 2, 3, 5, 10, 20, 50 | 12+ at the same K |
|---|---|---|---|---|
| X1 repro | 2002 | 0.330 | 2, 5, 5, 6, 6, 7, 8 | 1, 3, 3, 3, 3, 4, 5 |
| P (no H08, H13 in training) | 2015 | 0.265 | 3, 4, 5, 5, 5, 7, 8 | 2, 2, 3, 3, 3, 3, 5 |
| S1 shallow | 2002 | 0.329 | 2, 5, 6, 6, 7, 7, 8 | 1, 3, 3, 3, 4, 4, 5 |
| S2 deep | 2002 | 0.307 | 3, 5, 6, 6, 6, 7, 8 | 1, 2, 3, 3, 3, 4, 5 |
| S3 unweighted | 2002 | 0.356 | 3, 5, 5, 6, 7, 7, 7 | 2, 3, 3, 3, 4, 4, 5 |

Reproduction check: largest absolute difference between the refitted X1 scores and the X1 score file: 0.

## Each variant against the p-value ranking (flagged before reference; Holm over 12)

| Variant | K | Variant | p value | Variant only | p value only | p | min p | Holm p | diff (95% bootstrap) |
|---|---|---|---|---|---|---|---|---|---|
| P (no H08, H13 in training) | 1 | 3 | 2 | fidget spinners, melatonin | hoverboards | 1.000 | 0.250 | 1.000 | -0.12 to +0.24 |
| P (no H08, H13 in training) | 2 | 4 | 3 | fidget spinners | none | 1.000 | 1.000 | 1.000 | +0.00 to +0.18 |
| P (no H08, H13 in training) | 5 | 5 | 3 | fidget spinners, drones | none | 0.500 | 0.500 | 1.000 | +0.00 to +0.29 |
| S1 shallow | 1 | 2 | 2 | melatonin | trampoline parks | 1.000 | 0.500 | 1.000 | -0.18 to +0.18 |
| S1 shallow | 2 | 5 | 3 | fidget spinners, drones | none | 0.500 | 0.500 | 1.000 | +0.00 to +0.29 |
| S1 shallow | 5 | 6 | 3 | fidget spinners, electric scooters, drones | none | 0.250 | 0.250 | 1.000 | +0.00 to +0.35 |
| S2 deep | 1 | 3 | 2 | fidget spinners, electric scooters, melatonin | hoverboards, trampoline parks | 1.000 | 0.062 | 1.000 | -0.18 to +0.29 |
| S2 deep | 2 | 5 | 3 | fidget spinners, electric scooters | none | 0.500 | 0.500 | 1.000 | +0.00 to +0.29 |
| S2 deep | 5 | 6 | 3 | fidget spinners, electric scooters, drones | none | 0.250 | 0.250 | 1.000 | +0.00 to +0.35 |
| S3 unweighted | 1 | 3 | 2 | melatonin | none | 1.000 | 1.000 | 1.000 | +0.00 to +0.18 |
| S3 unweighted | 2 | 5 | 3 | fidget spinners, drones | none | 0.500 | 0.500 | 1.000 | +0.00 to +0.29 |
| S3 unweighted | 5 | 6 | 3 | fidget spinners, electric scooters, drones | none | 0.250 | 0.250 | 1.000 | +0.00 to +0.35 |
