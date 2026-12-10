# Z2. Alert-group size and relabelling (exploratory)

Arms: (a) X1 groups and labels; (b) a group is positive, and a hazard credited, only through its top term; (c) groups of 50 or more terms split into single-alert units with recomputed features. Forward GB with the X1 settings; Holm over the 9 sign tests. Feature-formula check on 200 one-term groups: largest absolute difference 0.

| Arm | Units | Positives | First model year | Forward AP |
|---|---|---|---|---|
| a current | 26479 | 309 | 2002 | 0.330 |
| b top-term labels | 26479 | 175 | 2007 | 0.200 |
| c split groups of 50+ | 60358 | 513 | 2001 | 0.279 |

| Arm | Ranking | K | Units per year | Terms per year | Median terms | Max terms | Flagged | 12+ | Flagged hazards |
|---|---|---|---|---|---|---|---|---|---|
| a current | GB forward | 1 | 12.0 | 1356.2 | 13 | 1218 | 2 | 1 | hoverboards, melatonin |
| a current | GB forward | 2 | 24.0 | 1446.4 | 4 | 1218 | 5 | 3 | hoverboards, fidget spinners, trampoline parks, melatonin, drones |
| a current | GB forward | 5 | 60.0 | 1606.3 | 2 | 1218 | 6 | 3 | hoverboards, fidget spinners, trampoline parks, electric scooters, melatonin, drones |
| a current | p value | 1 | 12.0 | 1253.4 | 9 | 1218 | 2 | 1 | hoverboards, trampoline parks |
| a current | p value | 2 | 24.0 | 1453.4 | 5 | 1218 | 3 | 2 | hoverboards, trampoline parks, melatonin |
| a current | p value | 5 | 60.0 | 1664.5 | 3 | 1218 | 3 | 2 | hoverboards, trampoline parks, melatonin |
| b top-term labels | GB forward | 1 | 12.0 | 172.6 | 1 | 632 | 1 | 0 | fidget spinners |
| b top-term labels | GB forward | 2 | 24.0 | 229.8 | 1 | 632 | 3 | 1 | hoverboards, fidget spinners, drones |
| b top-term labels | GB forward | 5 | 60.0 | 336.1 | 1 | 632 | 4 | 2 | hoverboards, fidget spinners, melatonin, drones |
| b top-term labels | p value | 1 | 12.0 | 1253.4 | 9 | 1218 | 1 | 1 | trampoline parks |
| b top-term labels | p value | 2 | 24.0 | 1453.4 | 5 | 1218 | 1 | 1 | trampoline parks |
| b top-term labels | p value | 5 | 60.0 | 1664.5 | 3 | 1218 | 2 | 1 | hoverboards, trampoline parks |
| c split groups of 50+ | GB forward | 1 | 12.0 | 38.3 | 1 | 43 | 4 | 2 | hoverboards, fidget spinners, trampoline parks, melatonin |
| c split groups of 50+ | GB forward | 2 | 24.0 | 79.3 | 1 | 46 | 6 | 4 | hoverboards, fidget spinners, trampoline parks, electric scooters, melatonin, drones |
| c split groups of 50+ | GB forward | 5 | 60.0 | 190.7 | 1 | 48 | 6 | 4 | hoverboards, fidget spinners, trampoline parks, electric scooters, melatonin, drones |
| c split groups of 50+ | p value | 1 | 12.0 | 77.7 | 2 | 49 | 2 | 1 | hoverboards, trampoline parks |
| c split groups of 50+ | p value | 2 | 24.0 | 138.5 | 1 | 49 | 3 | 2 | hoverboards, trampoline parks, melatonin |
| c split groups of 50+ | p value | 5 | 60.0 | 299.5 | 1 | 49 | 3 | 2 | hoverboards, trampoline parks, melatonin |

| Arm | K | GB | p value | GB only | p only | p | min p | Holm p |
|---|---|---|---|---|---|---|---|---|
| a current | 1 | 2 | 2 | melatonin | trampoline parks | 1.000 | 0.500 | 1.000 |
| a current | 2 | 5 | 3 | fidget spinners, drones | none | 0.500 | 0.500 | 1.000 |
| a current | 5 | 6 | 3 | fidget spinners, electric scooters, drones | none | 0.250 | 0.250 | 1.000 |
| b top-term labels | 1 | 1 | 1 | fidget spinners | trampoline parks | 1.000 | 0.500 | 1.000 |
| b top-term labels | 2 | 3 | 1 | hoverboards, fidget spinners, drones | trampoline parks | 0.625 | 0.125 | 1.000 |
| b top-term labels | 5 | 4 | 2 | fidget spinners, melatonin, drones | trampoline parks | 0.625 | 0.125 | 1.000 |
| c split groups of 50+ | 1 | 4 | 2 | fidget spinners, melatonin | none | 0.500 | 0.500 | 1.000 |
| c split groups of 50+ | 2 | 6 | 3 | fidget spinners, electric scooters, drones | none | 0.250 | 0.250 | 1.000 |
| c split groups of 50+ | 5 | 6 | 3 | fidget spinners, electric scooters, drones | none | 0.250 | 0.250 | 1.000 |
