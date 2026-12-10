# S2. Detector settings, decision rules and windows (TAIMMA 2027 paper 39)

Fixed in writing before the main runs (plan: `research/experiments/neiss-emerging-hazards/plan.md`).

## Replay
- Monthly replay; at month t only cases treated up to t are used. First evaluated month December 1999, last December 2024 (301 months).
- Recent window R = 12 months; baseline B = 36 months before it (24 to 35 months until November 2000).
- Units: unigrams and adjacent bigrams (alphabetic tokens of 3+ characters, in at least 5 narratives); product codes for the baseline detector.

## Term burst detector
- Conditional binomial test of recent count given recent + baseline count, probability N_r / (N_r + N_b).
- Tested if recent count >= 5; Benjamini-Hochberg at q = 0.05 across terms tested that month (nominal threshold).
- Alert: rejected, rate ratio (r/N_r) / ((b + 0.5)/N_b) >= 2, recent cases from >= 3 hospitals.
- Silence (censoring) window: a term that alerts is silent for 36 months.
- Alerts of one month sharing a word form one alert group.

## Matching and dating
- Term alert matches a hazard when >= 50% of the recent cases containing the term match the hazard's expression (S1).
- Product-code alert matches when hazard cases are >= 25% of the code's excess over baseline expectation (floored at one case).
- Alert dated at the end of the month whose data it uses; release-delay variant (R4) dates alerts on 30 April of the following year.
- Lead = reference date minus first matching alert date, in months; flagged before reference if positive.

## Decision rules
- R1: usable if >= 50% of hazards flagged 12+ months early with <= 10 alert groups per year; counts against if < 3 flagged before reference or > 50 groups per year.
- R2: terms beat codes if >= 4 more hazards flagged before reference and exact sign test p <= 0.025; counts against if terms flag no more than codes.
- R3: a component (multiplicity control, hospital rule) earns its place if removing it multiplies the workload by >= 2 while the full detector loses at most 1 hazard; counts against if the factor is < 1.2.
- R4: survives the release delay if >= 25% of hazards are still flagged; fails if fewer than 2.
- Between its two outcomes a rule is inconclusive. Proportions: exact (Clopper-Pearson) 95% intervals.
