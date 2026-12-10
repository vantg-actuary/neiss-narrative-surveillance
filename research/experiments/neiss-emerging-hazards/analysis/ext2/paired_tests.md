# Y1. Paired comparisons of rankings (exploratory)

Per hazard indicators: `per_hazard_rankings.csv`. Tests: `paired_tests.csv`. Exact two-sided sign test on discordant hazards; Holm over the 15 tests of each measure; paired bootstrap over the 17 hazards (10,000 resamples, seed 0). With d discordant hazards the smallest attainable p is 2 x 0.5^d.

## Flagged before reference

| K | A | B | A | B | A only | B only | p | min p | Holm p | diff (95% bootstrap) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | GB forward | p value | 2 | 2 | 1: melatonin | 1: trampoline parks | 1.000 | 0.500 | 1.000 | +0.00 (-0.18 to +0.18) |
| 1 | LR forward | p value | 2 | 2 | 1: melatonin | 1: trampoline parks | 1.000 | 0.500 | 1.000 | +0.00 (-0.18 to +0.18) |
| 1 | GB forward | LR forward | 2 | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 | +0.00 (+0.00 to +0.00) |
| 1 | GB forward | product codes | 2 | 2 | 1: melatonin | 1: electric scooters | 1.000 | 0.500 | 1.000 | +0.00 (-0.18 to +0.18) |
| 1 | p value | product codes | 2 | 2 | 1: trampoline parks | 1: electric scooters | 1.000 | 0.500 | 1.000 | +0.00 (-0.18 to +0.18) |
| 2 | GB forward | p value | 5 | 3 | 2: fidget spinners, drones | 0 | 0.500 | 0.500 | 1.000 | +0.12 (+0.00 to +0.29) |
| 2 | LR forward | p value | 4 | 3 | 1: drones | 0 | 1.000 | 1.000 | 1.000 | +0.06 (+0.00 to +0.18) |
| 2 | GB forward | LR forward | 5 | 4 | 1: fidget spinners | 0 | 1.000 | 1.000 | 1.000 | +0.06 (+0.00 to +0.18) |
| 2 | GB forward | product codes | 5 | 2 | 4: fidget spinners, trampoline parks, melatonin, drones | 1: electric scooters | 0.375 | 0.062 | 1.000 | +0.18 (-0.06 to +0.41) |
| 2 | p value | product codes | 3 | 2 | 2: trampoline parks, melatonin | 1: electric scooters | 1.000 | 0.250 | 1.000 | +0.06 (-0.12 to +0.24) |
| 5 | GB forward | p value | 6 | 3 | 3: fidget spinners, electric scooters, drones | 0 | 0.250 | 0.250 | 1.000 | +0.18 (+0.00 to +0.35) |
| 5 | LR forward | p value | 5 | 3 | 2: electric scooters, drones | 0 | 0.500 | 0.500 | 1.000 | +0.12 (+0.00 to +0.29) |
| 5 | GB forward | LR forward | 6 | 5 | 1: fidget spinners | 0 | 1.000 | 1.000 | 1.000 | +0.06 (+0.00 to +0.18) |
| 5 | GB forward | product codes | 6 | 2 | 4: fidget spinners, trampoline parks, melatonin, drones | 0 | 0.125 | 0.125 | 1.000 | +0.24 (+0.06 to +0.47) |
| 5 | p value | product codes | 3 | 2 | 2: trampoline parks, melatonin | 1: electric scooters | 1.000 | 0.250 | 1.000 | +0.06 (-0.12 to +0.24) |

## Flagged 12 or more months before

| K | A | B | A | B | A only | B only | p | min p | Holm p | diff (95% bootstrap) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | GB forward | p value | 1 | 1 | 1: melatonin | 1: trampoline parks | 1.000 | 0.500 | 1.000 | +0.00 (-0.18 to +0.18) |
| 1 | LR forward | p value | 1 | 1 | 1: melatonin | 1: trampoline parks | 1.000 | 0.500 | 1.000 | +0.00 (-0.18 to +0.18) |
| 1 | GB forward | LR forward | 1 | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 | +0.00 (+0.00 to +0.00) |
| 1 | GB forward | product codes | 1 | 0 | 1: melatonin | 0 | 1.000 | 1.000 | 1.000 | +0.06 (+0.00 to +0.18) |
| 1 | p value | product codes | 1 | 0 | 1: trampoline parks | 0 | 1.000 | 1.000 | 1.000 | +0.06 (+0.00 to +0.18) |
| 2 | GB forward | p value | 3 | 2 | 1: drones | 0 | 1.000 | 1.000 | 1.000 | +0.06 (+0.00 to +0.18) |
| 2 | LR forward | p value | 3 | 2 | 1: drones | 0 | 1.000 | 1.000 | 1.000 | +0.06 (+0.00 to +0.18) |
| 2 | GB forward | LR forward | 3 | 3 | 0 | 0 | 1.000 | 1.000 | 1.000 | +0.00 (+0.00 to +0.00) |
| 2 | GB forward | product codes | 3 | 0 | 3: trampoline parks, melatonin, drones | 0 | 0.250 | 0.250 | 1.000 | +0.18 (+0.00 to +0.35) |
| 2 | p value | product codes | 2 | 0 | 2: trampoline parks, melatonin | 0 | 0.500 | 0.500 | 1.000 | +0.12 (+0.00 to +0.29) |
| 5 | GB forward | p value | 3 | 2 | 1: drones | 0 | 1.000 | 1.000 | 1.000 | +0.06 (+0.00 to +0.18) |
| 5 | LR forward | p value | 3 | 2 | 1: drones | 0 | 1.000 | 1.000 | 1.000 | +0.06 (+0.00 to +0.18) |
| 5 | GB forward | LR forward | 3 | 3 | 0 | 0 | 1.000 | 1.000 | 1.000 | +0.00 (+0.00 to +0.00) |
| 5 | GB forward | product codes | 3 | 0 | 3: trampoline parks, melatonin, drones | 0 | 0.250 | 0.250 | 1.000 | +0.18 (+0.00 to +0.35) |
| 5 | p value | product codes | 2 | 0 | 2: trampoline parks, melatonin | 0 | 0.500 | 0.500 | 1.000 | +0.12 (+0.00 to +0.29) |
