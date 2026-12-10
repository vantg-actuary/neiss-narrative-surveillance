# Plan rules applied outside the analysis tool

Computed by `analysis/plan_rules.py` from each run's `summary.json` and `hazards_scored.csv` (last attempt).
Intervals are exact binomial (Clopper-Pearson) 95% intervals over hazards, as the Analysis plan names.

## C0
H08 detected_before = 1, detected_any = 1. Rule outcome: **supports**.

## C1
recall_12m = 5 of 17 = 0.2941, 95% interval [0.1031, 0.5596]; hazards detected before reference = 8; alert groups per year = 1055.6.
Rule: recall_12m >= 0.50 with burden <= 10 supports; fewer than 3 detected before reference or burden > 50 counts against.
Rule outcome: **counts against** (burden above 50).

## C2
Detected before reference: A1 8, A2 2, difference 6 hazards; discordant hazards 6 (A1 only) and 0 (A2 only); exact two-sided sign test p = 0.0312.
Rule: difference >= 4 with p <= 0.025 supports; difference <= 0 counts against.
Rule outcome: **inconclusive**.

## C3
A5 no multiplicity control: burden 1585.3, ratio to A1 1.50; detected before reference 10 against 8 for A1 (A1 loses 2). Component outcome: inconclusive.
A6 no hospital rule: burden 1171.9, ratio to A1 1.11; detected before reference 8 against 8 for A1 (A1 loses 0). Component outcome: counts against.
Rule: A5 or A6 burden at least 2 times A1 with A1 losing at most 1 hazard supports; ratio below 1.2 counts against.
Rule outcome: **inconclusive** (one component inconclusive, one counts against, none supports).

## C4
recall_before with alerts dated at public release = 6 of 17 = 0.3529, 95% interval [0.1421, 0.6167].
Rule: recall_before >= 0.25 supports; fewer than 2 hazards counts against.
Rule outcome: **supports**.

## Other figures used in the report
A1 recall_before = 8 of 17 = 0.4706, 95% interval [0.2298, 0.7219].
A1 median lead among hazards detected before reference = 31.1 months.
A1 alerts (terms) per year = 3199.9; alert groups per year = 1055.6; evaluated months 1999-12 to 2024-12.
A3 naive ratio: detected before reference 10, 12+ months before 7, alert groups per year 2002.9.
A2 product codes: detected before reference 2, 12+ months before 0, alert groups per year 12.2.
