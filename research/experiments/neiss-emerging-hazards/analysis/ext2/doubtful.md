# Y7. Sensitivity of the main counts to the two doubtful detections (exploratory)

Doubtful first alerts: H02 (magnet sets) on MAGNETIC BALL, 2005-06; H09 (electric scooters) on ELECTRIC SCOOTER, 2001-12. Files: `doubtful_sensitivity.csv`, `doubtful_next_alerts.csv`, `doubtful_r2.csv`.

| Arm | Variant | Hazards | Flagged (95% CI) | 12+ (95% CI) | Median lead |
|---|---|---|---|---|---|
| term burst detector | planned | 17 | 8 (0.23 to 0.72) | 5 (0.10 to 0.56) | 31.1 |
| term burst detector | A (H02, H09 removed) | 15 | 6 (0.16 to 0.68) | 3 (0.04 to 0.48) | 19.0 |
| term burst detector | B (H02, H09 not flagged by text) | 17 | 6 (0.14 to 0.62) | 3 (0.04 to 0.43) | 19.0 |
| term burst detector | C (next matched alert) | 17 | 8 (0.23 to 0.72) | 4 (0.07 to 0.50) | 19.0 |
| product codes | planned | 17 | 2 (0.01 to 0.36) | 0 (0.00 to 0.20) | 7.1 |
| product codes | A (H02, H09 removed) | 15 | 1 (0.00 to 0.32) | 0 (0.00 to 0.22) | 6.2 |
| product codes | B (H02, H09 not flagged by text) | 17 | 2 (0.01 to 0.36) | 0 (0.00 to 0.20) | 7.1 |
| product codes | C (next matched alert) | 17 | 1 (0.00 to 0.29) | 0 (0.00 to 0.20) | 6.2 |
| naive term ratio | planned | 17 | 10 (0.33 to 0.82) | 7 (0.18 to 0.67) | 46.0 |
| naive term ratio | A (H02, H09 removed) | 15 | 8 (0.27 to 0.79) | 5 (0.12 to 0.62) | 45.0 |
| naive term ratio | B (H02, H09 not flagged by text) | 17 | 8 (0.23 to 0.72) | 5 (0.10 to 0.56) | 45.0 |
| naive term ratio | C (next matched alert) | 17 | 10 (0.33 to 0.82) | 7 (0.18 to 0.67) | 36.4 |
| GB forward K=1 | planned | 17 | 2 (0.01 to 0.36) | 1 (0.00 to 0.29) | 12.6 |
| GB forward K=1 | A (H02, H09 removed) | 15 | 2 (0.02 to 0.40) | 1 (0.00 to 0.32) | 12.6 |
| GB forward K=1 | B (H02, H09 not flagged by text) | 17 | 2 (0.01 to 0.36) | 1 (0.00 to 0.29) | 12.6 |
| GB forward K=1 | C (next matched alert) | 17 | 2 (0.01 to 0.36) | 1 (0.00 to 0.29) | 12.6 |
| GB forward K=2 | planned | 17 | 5 (0.10 to 0.56) | 3 (0.04 to 0.43) | 19.0 |
| GB forward K=2 | A (H02, H09 removed) | 15 | 5 (0.12 to 0.62) | 3 (0.04 to 0.48) | 19.0 |
| GB forward K=2 | B (H02, H09 not flagged by text) | 17 | 5 (0.10 to 0.56) | 3 (0.04 to 0.43) | 19.0 |
| GB forward K=2 | C (next matched alert) | 17 | 5 (0.10 to 0.56) | 3 (0.04 to 0.43) | 19.0 |
| GB forward K=5 | planned | 17 | 6 (0.14 to 0.62) | 3 (0.04 to 0.43) | 19.0 |
| GB forward K=5 | A (H02, H09 removed) | 15 | 5 (0.12 to 0.62) | 3 (0.04 to 0.48) | 30.1 |
| GB forward K=5 | B (H02, H09 not flagged by text) | 17 | 5 (0.10 to 0.56) | 3 (0.04 to 0.43) | 30.1 |
| GB forward K=5 | C (next matched alert) | 17 | 5 (0.10 to 0.56) | 3 (0.04 to 0.43) | 30.1 |
| p value K=1 | planned | 17 | 2 (0.01 to 0.36) | 1 (0.00 to 0.29) | 14.6 |
| p value K=1 | A (H02, H09 removed) | 15 | 2 (0.02 to 0.40) | 1 (0.00 to 0.32) | 14.6 |
| p value K=1 | B (H02, H09 not flagged by text) | 17 | 2 (0.01 to 0.36) | 1 (0.00 to 0.29) | 14.6 |
| p value K=1 | C (next matched alert) | 17 | 2 (0.01 to 0.36) | 1 (0.00 to 0.29) | 14.6 |
| p value K=2 | planned | 17 | 3 (0.04 to 0.43) | 2 (0.01 to 0.36) | 19.0 |
| p value K=2 | A (H02, H09 removed) | 15 | 3 (0.04 to 0.48) | 2 (0.02 to 0.40) | 19.0 |
| p value K=2 | B (H02, H09 not flagged by text) | 17 | 3 (0.04 to 0.43) | 2 (0.01 to 0.36) | 19.0 |
| p value K=2 | C (next matched alert) | 17 | 3 (0.04 to 0.43) | 2 (0.01 to 0.36) | 19.0 |
| p value K=5 | planned | 17 | 3 (0.04 to 0.43) | 2 (0.01 to 0.36) | 19.0 |
| p value K=5 | A (H02, H09 removed) | 15 | 3 (0.04 to 0.48) | 2 (0.02 to 0.40) | 19.0 |
| p value K=5 | B (H02, H09 not flagged by text) | 17 | 3 (0.04 to 0.43) | 2 (0.01 to 0.36) | 19.0 |
| p value K=5 | C (next matched alert) | 17 | 3 (0.04 to 0.43) | 2 (0.01 to 0.36) | 19.0 |

## Next matched alert after the doubtful one

| Arm | Hazard | First alert | Lead | Next alert | Lead |
|---|---|---|---|---|---|
| term burst detector | H02 | 2005-06 | 58.9 | 2007-01 | 39.8 |
| term burst detector | H09 | 2001-12 | 32.1 | 2004-01 | 7.1 |
| product codes | H02 |  |  |  |  |
| product codes | H09 | 2003-12 | 8.1 | 2020-01 | -184.9 |
| naive term ratio | H02 | 2005-06 | 58.9 | 2007-01 | 39.8 |
| naive term ratio | H09 | 2001-09 | 35.1 | 2003-07 | 13.1 |
| GB forward K=1 | H02 | 2019-06 | -109.1 | 2019-09 | -112.1 |
| GB forward K=1 | H09 | 2018-10 | -169.9 | 2020-05 | -188.9 |
| GB forward K=2 | H02 | 2019-06 | -109.1 | 2019-09 | -112.1 |
| GB forward K=2 | H09 | 2018-10 | -169.9 | 2020-05 | -188.9 |
| GB forward K=5 | H02 | 2019-06 | -109.1 | 2019-09 | -112.1 |
| GB forward K=5 | H09 | 2004-01 | 7.1 | 2018-10 | -169.9 |
| p value K=1 | H02 | 2019-06 | -109.1 | 2019-09 | -112.1 |
| p value K=1 | H09 | 2018-10 | -169.9 | 2020-05 | -188.9 |
| p value K=2 | H02 | 2019-06 | -109.1 | 2019-09 | -112.1 |
| p value K=2 | H09 | 2018-10 | -169.9 | 2020-05 | -188.9 |
| p value K=5 | H02 | 2019-06 | -109.1 | 2019-09 | -112.1 |
| p value K=5 | H09 | 2018-10 | -169.9 | 2020-05 | -188.9 |

## Rule R2 (terms vs product codes) under each variant

| Variant | Hazards | Terms | Codes | Terms only | Codes only | Sign-test p | Smallest attainable p |
|---|---|---|---|---|---|---|---|
| planned | 17 | 8 | 2 | 6 (magnet sets, fidget spinners, laundry pods, trampoline parks, melatonin, drones) | 0 () | 0.031 | 0.031 |
| A (H02, H09 removed) | 15 | 6 | 1 | 5 (fidget spinners, laundry pods, trampoline parks, melatonin, drones) | 0 () | 0.062 | 0.062 |
| B (H02, H09 not flagged by text) | 17 | 6 | 2 | 5 (fidget spinners, laundry pods, trampoline parks, melatonin, drones) | 1 (electric scooters) | 0.219 | 0.031 |
| C (next matched alert) | 17 | 8 | 1 | 7 (magnet sets, fidget spinners, laundry pods, trampoline parks, electric scooters, melatonin, drones) | 0 () | 0.016 | 0.016 |
