# Y4. Surveillance-standard count detectors (exploratory)

Definitions: extension_protocol.md, addendum 2. Files: `surveillance_baselines.csv`, `surveillance_per_hazard.csv`, `surveillance_tests.csv`. For reference (planned runs): term burst detector 15 any, 8 flagged, 5 at 12+, 1,055.6 groups per year; burst on product codes 4, 2, 0, 12.2; burst p-value ranking at K = 1, 2, 5: 2, 3, 3 flagged.

## At the textbook thresholds

| Detector | Alerts per year | Groups per year | Any | Flagged | 12+ | Median lead | Flagged hazards |
|---|---|---|---|---|---|---|---|
| EARS C1, product codes | 95.3 | 95.3 | 14 | 8 | 6 | 37.3 | water beads, hoverboards, fidget spinners, trampoline parks, wheeled shoes, electric scooters, melatonin, hand sanitizer |
| EARS C2, product codes | 97.3 | 97.3 | 16 | 9 | 7 | 38.1 | water beads, hoverboards, fidget spinners, trampoline parks, wheeled shoes, electric scooters, melatonin, hand sanitizer, caster boards |
| EARS C3, product codes | 125.8 | 125.8 | 16 | 11 | 9 | 52.0 | water beads, magnet sets, hoverboards, trampoline parks, wheeled shoes, electric scooters, e-cigarettes, melatonin, hand sanitizer, drones, caster boards |
| CUSUM, product codes | 64.2 | 64.2 | 13 | 7 | 4 | 12.1 | water beads, hoverboards, trampoline parks, wheeled shoes, electric scooters, e-cigarettes, melatonin |
| EARS C1, terms | 4725.5 | 1105.9 | 13 | 5 | 2 | 8.1 | hoverboards, fidget spinners, trampoline parks, electric scooters, melatonin |
| EARS C2, terms | 4893.6 | 1109.7 | 13 | 5 | 2 | 8.1 | hoverboards, fidget spinners, trampoline parks, electric scooters, melatonin |
| EARS C3, terms | 6861.5 | 1406.3 | 13 | 5 | 3 | 12.1 | hoverboards, fidget spinners, trampoline parks, electric scooters, melatonin |
| CUSUM, terms | 4481.7 | 1095.1 | 13 | 6 | 4 | 24.1 | magnet sets, hoverboards, fidget spinners, trampoline parks, electric scooters, melatonin |

## Matched-workload frontier (top K groups per month by the largest statistic): flagged before reference

| Detector | K=1 | K=2 | K=3 | K=5 | K=10 | K=20 | K=50 |
|---|---|---|---|---|---|---|---|
| EARS C1, product codes | 1 (12/yr) | 3 (24/yr) | 5 (35/yr) | 6 (54/yr) | 7 (79/yr) | 8 (93/yr) | 8 (95/yr) |
| EARS C2, product codes | 2 (12/yr) | 4 (24/yr) | 4 (34/yr) | 6 (52/yr) | 7 (77/yr) | 8 (92/yr) | 9 (97/yr) |
| EARS C3, product codes | 1 (12/yr) | 1 (24/yr) | 2 (35/yr) | 6 (55/yr) | 9 (90/yr) | 10 (114/yr) | 11 (125/yr) |
| CUSUM, product codes | 2 (11/yr) | 2 (22/yr) | 4 (31/yr) | 5 (43/yr) | 7 (58/yr) | 7 (63/yr) | 7 (64/yr) |
| EARS C1, terms | 2 (12/yr) | 2 (24/yr) | 2 (36/yr) | 2 (60/yr) | 3 (120/yr) | 4 (240/yr) | 5 (600/yr) |
| EARS C2, terms | 2 (12/yr) | 2 (24/yr) | 2 (36/yr) | 2 (60/yr) | 4 (120/yr) | 4 (240/yr) | 5 (600/yr) |
| EARS C3, terms | 4 (12/yr) | 4 (24/yr) | 4 (36/yr) | 4 (60/yr) | 5 (120/yr) | 5 (240/yr) | 5 (600/yr) |
| CUSUM, terms | 2 (12/yr) | 2 (24/yr) | 2 (36/yr) | 3 (60/yr) | 4 (120/yr) | 4 (240/yr) | 6 (599/yr) |

## Against the burst detector's p-value ranking at the same K (Holm over 24)

| Detector | K | Detector | Burst p | Detector only | Burst only | p | min p | Holm p | diff (95% bootstrap) |
|---|---|---|---|---|---|---|---|---|---|
| EARS C1, product codes | 1 | 1 | 2 | wheeled shoes | hoverboards, trampoline parks | 1.000 | 0.250 | 1.000 | -0.24 to +0.12 |
| EARS C1, product codes | 2 | 3 | 3 | wheeled shoes | trampoline parks | 1.000 | 0.500 | 1.000 | -0.18 to +0.18 |
| EARS C1, product codes | 5 | 6 | 3 | fidget spinners, wheeled shoes, hand sanitizer | none | 0.250 | 0.250 | 1.000 | +0.00 to +0.35 |
| EARS C2, product codes | 1 | 2 | 2 | wheeled shoes | trampoline parks | 1.000 | 0.500 | 1.000 | -0.18 to +0.18 |
| EARS C2, product codes | 2 | 4 | 3 | wheeled shoes, hand sanitizer, caster boards | trampoline parks, melatonin | 1.000 | 0.062 | 1.000 | -0.18 to +0.29 |
| EARS C2, product codes | 5 | 6 | 3 | wheeled shoes, hand sanitizer, caster boards | none | 0.250 | 0.250 | 1.000 | +0.00 to +0.35 |
| EARS C3, product codes | 1 | 1 | 2 | melatonin | hoverboards, trampoline parks | 1.000 | 0.250 | 1.000 | -0.24 to +0.12 |
| EARS C3, product codes | 2 | 1 | 3 | none | hoverboards, trampoline parks | 0.500 | 0.500 | 1.000 | -0.29 to +0.00 |
| EARS C3, product codes | 5 | 6 | 3 | magnet sets, wheeled shoes, hand sanitizer | none | 0.250 | 0.250 | 1.000 | +0.00 to +0.35 |
| CUSUM, product codes | 1 | 2 | 2 | electric scooters | trampoline parks | 1.000 | 0.500 | 1.000 | -0.18 to +0.18 |
| CUSUM, product codes | 2 | 2 | 3 | electric scooters | trampoline parks, melatonin | 1.000 | 0.250 | 1.000 | -0.24 to +0.12 |
| CUSUM, product codes | 5 | 5 | 3 | water beads, electric scooters, e-cigarettes | trampoline parks | 0.625 | 0.125 | 1.000 | -0.12 to +0.35 |
| EARS C1, terms | 1 | 2 | 2 | melatonin | trampoline parks | 1.000 | 0.500 | 1.000 | -0.18 to +0.18 |
| EARS C1, terms | 2 | 2 | 3 | none | trampoline parks | 1.000 | 1.000 | 1.000 | -0.18 to +0.00 |
| EARS C1, terms | 5 | 2 | 3 | none | trampoline parks | 1.000 | 1.000 | 1.000 | -0.18 to +0.00 |
| EARS C2, terms | 1 | 2 | 2 | none | none | 1.000 | 1.000 | 1.000 | +0.00 to +0.00 |
| EARS C2, terms | 2 | 2 | 3 | none | melatonin | 1.000 | 1.000 | 1.000 | -0.18 to +0.00 |
| EARS C2, terms | 5 | 2 | 3 | none | melatonin | 1.000 | 1.000 | 1.000 | -0.18 to +0.00 |
| EARS C3, terms | 1 | 4 | 2 | electric scooters, melatonin | none | 0.500 | 0.500 | 1.000 | +0.00 to +0.29 |
| EARS C3, terms | 2 | 4 | 3 | electric scooters | none | 1.000 | 1.000 | 1.000 | +0.00 to +0.18 |
| EARS C3, terms | 5 | 4 | 3 | electric scooters | none | 1.000 | 1.000 | 1.000 | +0.00 to +0.18 |
| CUSUM, terms | 1 | 2 | 2 | electric scooters | trampoline parks | 1.000 | 0.500 | 1.000 | -0.18 to +0.18 |
| CUSUM, terms | 2 | 2 | 3 | electric scooters | trampoline parks, melatonin | 1.000 | 0.250 | 1.000 | -0.24 to +0.12 |
| CUSUM, terms | 5 | 3 | 3 | electric scooters | melatonin | 1.000 | 0.500 | 1.000 | -0.18 to +0.18 |
