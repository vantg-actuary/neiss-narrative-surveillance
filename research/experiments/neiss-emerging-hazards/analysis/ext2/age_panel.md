# Y6 (b) age-stratified monitors and Y9 stable hospital panel (exploratory)

The planned term burst detector, unchanged, replayed on subsets of cases (`ext2_subset_counts.py`, runs in `runs/`). Files: `age_panel.csv`, `age_panel_leads.csv`. Reproduction check: the full-data rerun in `runs/repro_full` gives the same per-hazard results and 1,055.64 groups per year as the planned run E2-A1-D1-s0.

| Monitor | Any | Flagged (95% CI) | 12+ | Median lead | Groups per year | Flagged: ingestion (of 7) | ride-on (of 6) | other (of 4) |
|---|---|---|---|---|---|---|---|---|
| all ages (planned) | 15 | 8 (0.23 to 0.72) | 5 | 31.1 | 1055.6 | 3 | 3 | 2 |
| band under 5 | 12 | 6 (0.14 to 0.62) | 3 | 12.4 | 591.1 | 3 | 2 | 1 |
| band 5 to 12 | 12 | 7 (0.18 to 0.67) | 5 | 13.1 | 623.0 | 1 | 4 | 2 |
| band 13 to 17 | 9 | 2 (0.01 to 0.36) | 1 | 18.6 | 488.6 | 0 | 2 | 0 |
| union of the three bands | 14 | 9 (0.28 to 0.77) | 6 | 13.1 | 1702.8 | 3 | 4 | 2 |
| stable hospital panel (50 hospitals) | 14 | 9 (0.28 to 0.77) | 5 | 31.0 | 885.4 | 4 | 3 | 2 |

## Lead in months per hazard (positive: alert before reference; blank: no matched alert)

| Hazard | all ages (planned) | under 5 | 5 to 12 | 13 to 17 | union of the three bands | stable hospital panel |
|---|---|---|---|---|---|---|
| H01 | -90.4 | -105.4 | -96.5 |  | -96.5 | -99.4 |
| H02 | +58.9 | +58.9 | +44.8 | -122.1 | +58.9 | +39.8 |
| H03 | +6.2 | +3.2 | +6.2 | +5.2 | +6.2 | +6.2 |
| H04 | +7.8 | +5.8 | +6.8 | -0.2 | +6.8 | +6.8 |
| H05 | +1.6 | +1.6 | -23.4 |  | +1.6 | +0.6 |
| H06 | +30.1 | +19.0 | +33.0 | +32.0 | +33.0 | +59.1 |
| H07 | -2.0 |  | +52.0 | -29.0 | +52.0 | -2.0 |
| H09 | +32.1 | -184.9 | +13.1 | -141.9 | +13.1 | +31.0 |
| H10 | -6.9 | -6.9 |  | -68.9 | -6.9 | +1.1 |
| H11 | -82.0 | -82.0 | -105.9 | -117.9 | -82.0 | -82.0 |
| H12 | +60.0 | +60.0 |  |  | +60.0 | +55.0 |
| H14 | -48.7 |  |  |  |  |  |
| H15 | -12.9 | -12.9 | -167.0 |  | -12.9 | -12.0 |
| H17 | -211.4 | -259.4 | -212.4 | -224.4 | -212.4 | -211.4 |
| H18 | +33.0 |  | +12.0 |  | +12.0 | +31.0 |
| H19 |  |  |  |  |  |  |
| H20 |  |  |  |  |  |  |
