# Y4, post hoc: product-code detectors under a stricter matching rule

Rule written in execution.md before this was computed. Planned rule: hazard cases in the 12-month window at least 25% of the code's excess, floored at 1. Strict: excess at least 1 case, hazard cases at least 25% of it and at least 5. File: `codes_strict.csv`. Groups per year are unchanged by the rule (`surveillance.md`).

| Detector | Rule | Any | Flagged | 12+ | Median lead | Flagged hazards |
|---|---|---|---|---|---|---|
| EARS C1, product codes | planned | 14 | 8 | 6 | 37.3 | water beads, hoverboards, fidget spinners, trampoline parks, wheeled shoes, electric scooters, melatonin, hand sanitizer |
| EARS C1, product codes | strict (post hoc) | 10 | 1 | 1 | 13.1 | electric scooters |
| EARS C2, product codes | planned | 16 | 9 | 7 | 38.1 | water beads, hoverboards, fidget spinners, trampoline parks, wheeled shoes, electric scooters, melatonin, hand sanitizer, caster boards |
| EARS C2, product codes | strict (post hoc) | 12 | 3 | 3 | 35.0 | wheeled shoes, electric scooters, melatonin |
| EARS C3, product codes | planned | 16 | 11 | 9 | 52.0 | water beads, magnet sets, hoverboards, trampoline parks, wheeled shoes, electric scooters, e-cigarettes, melatonin, hand sanitizer, drones, caster boards |
| EARS C3, product codes | strict (post hoc) | 12 | 3 | 2 | 13.1 | trampoline parks, wheeled shoes, electric scooters |
| CUSUM, product codes | planned | 13 | 7 | 4 | 12.1 | water beads, hoverboards, trampoline parks, wheeled shoes, electric scooters, e-cigarettes, melatonin |
| CUSUM, product codes | strict (post hoc) | 12 | 4 | 2 | 9.6 | hoverboards, trampoline parks, electric scooters, melatonin |
| burst, product codes (planned) | planned | 4 | 2 | 0 | 7.1 | hoverboards, electric scooters |
| burst, product codes (planned) | strict (post hoc) | 4 | 2 | 0 | 7.1 | hoverboards, electric scooters |
