# Z0. Alert-group size audit (descriptive)

Source: `data/neiss/ext/alert_groups.parquet` and the X1 scores.

| Groups | n | median terms | 90th pct | max | >=20 terms | >=50 terms |
|---|---|---|---|---|---|---|
| all | 26479 | 1 | 3 | 1218 | 256 | 123 |
| matching a confirmatory hazard | 166 | 2 | 481 | 1205 | 42 | 32 |
| X1 positives | 309 | 2 | 297 | 1205 | 89 | 71 |

## First early matching group of each hazard flagged before reference

| Hazard | Month | Terms in group | Top term | Top term matches |
|---|---|---|---|---|
| H02 | 2005-06 | 3 | MAGNETIC BALL | yes |
| H03 | 2015-12 | 46 | WHEN WAS | no |
| H04 | 2017-05 | 2 | FIDGET | yes |
| H05 | 2012-08 | 2 | DETERGENT PACKET | yes |
| H06 | 2014-02 | 2 | TRAMPOLINE FOOT | no |
| H09 | 2001-12 | 1 | ELECTRIC SCOOTER | yes |
| H12 | 2014-08 | 5 | HOME RIGHT | no |
| H18 | 2017-01 | 1 | DRONE | yes |

## Terms read per year

| Reading | Groups per year | Terms per year |
|---|---|---|
| every group | 1055.6 | 3199.9 |
| p value, K=1 | 12.0 | 1253.4 |
| p value, K=2 | 24.0 | 1453.4 |
| p value, K=5 | 60.0 | 1664.5 |
| GB forward, K=1 | 12.0 | 1356.2 |
| GB forward, K=2 | 24.0 | 1446.4 |
| GB forward, K=5 | 60.0 | 1606.3 |

Stable panel: 50 of 109 hospitals report cases in all 28 years; they hold 67.7% of cases (`panel_denominators.json`).
