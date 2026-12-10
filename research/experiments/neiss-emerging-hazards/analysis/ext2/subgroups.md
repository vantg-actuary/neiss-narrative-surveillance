# Y6 (a). Detection and lead by clinical class and by age band (exploratory)

Classes fixed in extension_protocol.md, addendum 2. Age band from the median age of each hazard's matching cases (`analysis/ext/hazard_profiles.csv`). Lead in months; median among hazards flagged before reference, and among all hazards with any alert. File: `subgroups.csv`.

| Grouping | Level | Hazards | Arm | Flagged (95% CI) | 12+ | Median lead, flagged | Median lead, any alert | Alerting at any time |
|---|---|---|---|---|---|---|---|---|
| class | ingestion and poisoning | 7 | term burst detector | 3 (0.10 to 0.82) | 2 | 58.9 | -6.9 | 7 |
| class | ingestion and poisoning | 7 | product codes | 0 (0.00 to 0.41) | 0 | nan | -30.3 | 1 |
| class | ingestion and poisoning | 7 | naive term ratio | 4 (0.18 to 0.90) | 3 | 68.5 | 2.6 | 7 |
| class | ingestion and poisoning | 7 | GB forward, K=2 | 1 (0.00 to 0.58) | 1 | 19.0 | -34.4 | 7 |
| class | ingestion and poisoning | 7 | p value, K=2 | 1 (0.00 to 0.58) | 1 | 19.0 | -34.4 | 5 |
| class | ride-on and fall | 6 | term burst detector | 3 (0.12 to 0.88) | 2 | 30.1 | 6.2 | 5 |
| class | ride-on and fall | 6 | product codes | 2 (0.04 to 0.78) | 0 | 7.2 | 6.2 | 3 |
| class | ride-on and fall | 6 | naive term ratio | 4 (0.22 to 0.96) | 3 | 46.0 | 35.1 | 5 |
| class | ride-on and fall | 6 | GB forward, K=2 | 2 (0.04 to 0.78) | 1 | 14.6 | -9.0 | 5 |
| class | ride-on and fall | 6 | p value, K=2 | 2 (0.04 to 0.78) | 1 | 14.6 | -21.0 | 5 |
| class | other | 4 | term burst detector | 2 (0.07 to 0.93) | 1 | 20.4 | 7.8 | 3 |
| class | other | 4 | product codes | 0 (0.00 to 0.60) | 0 | nan | nan | 0 |
| class | other | 4 | naive term ratio | 2 (0.07 to 0.93) | 1 | 20.4 | 7.8 | 3 |
| class | other | 4 | GB forward, K=2 | 2 (0.07 to 0.93) | 1 | 16.9 | 0.8 | 3 |
| class | other | 4 | p value, K=2 | 0 (0.00 to 0.60) | 0 | nan | nan | 0 |
| age band of cases | under 5 | 7 | term burst detector | 2 (0.04 to 0.71) | 1 | 30.8 | -9.9 | 6 |
| age band of cases | under 5 | 7 | product codes | 0 (0.00 to 0.41) | 0 | nan | -30.3 | 1 |
| age band of cases | under 5 | 7 | naive term ratio | 3 (0.10 to 0.82) | 2 | 78.1 | -0.6 | 6 |
| age band of cases | under 5 | 7 | GB forward, K=2 | 1 (0.00 to 0.58) | 1 | 19.0 | -33.1 | 6 |
| age band of cases | under 5 | 7 | p value, K=2 | 1 (0.00 to 0.58) | 1 | 19.0 | -24.6 | 4 |
| age band of cases | 5 to 12 | 9 | term burst detector | 6 (0.30 to 0.93) | 4 | 31.1 | 18.9 | 8 |
| age band of cases | 5 to 12 | 9 | product codes | 2 (0.03 to 0.60) | 0 | 7.2 | 7.2 | 2 |
| age band of cases | 5 to 12 | 9 | naive term ratio | 7 (0.40 to 0.97) | 5 | 35.1 | 34.0 | 8 |
| age band of cases | 5 to 12 | 9 | GB forward, K=2 | 4 (0.14 to 0.79) | 2 | 14.6 | -4.1 | 8 |
| age band of cases | 5 to 12 | 9 | p value, K=2 | 2 (0.03 to 0.60) | 1 | 14.6 | -21.0 | 5 |
| age band of cases | 13 to 17 | 1 | term burst detector | 0 (0.00 to 0.97) | 0 | nan | -211.4 | 1 |
| age band of cases | 13 to 17 | 1 | product codes | 0 (0.00 to 0.97) | 0 | nan | -216.4 | 1 |
| age band of cases | 13 to 17 | 1 | naive term ratio | 0 (0.00 to 0.97) | 0 | nan | -211.4 | 1 |
| age band of cases | 13 to 17 | 1 | GB forward, K=2 | 0 (0.00 to 0.97) | 0 | nan | -211.4 | 1 |
| age band of cases | 13 to 17 | 1 | p value, K=2 | 0 (0.00 to 0.97) | 0 | nan | -211.4 | 1 |

Term burst detector, ingestion vs ride-on, flagged before reference: 3 of 7 against 3 of 6; Fisher's exact test p = 1.000 (descriptive, no correction).

Per-hazard leads of the term burst detector by class:

- ingestion and poisoning: H01 -90.4; H02 +58.9; H05 +1.6; H10 -6.9; H11 -82.0; H12 +60.0; H15 -12.9
- ride-on and fall: H03 +6.2; H06 +30.1; H07 -2.0; H09 +32.1; H17 -211.4; H19 no alert
- other: H04 +7.8; H14 -48.7; H18 +33.0; H20 no alert
