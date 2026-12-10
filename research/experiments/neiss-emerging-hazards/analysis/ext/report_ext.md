# Extension results (all exploratory)

Protocol: `extension_protocol.md`, fixed before each analysis ran (X1 to X4 first, X5 as a dated addendum). Every number below is copied from a file in this folder, named next to it. Nothing was tuned and every variant computed is reported. Code: `code/neiss/` at commits 1e831ad to 7eebc96. The analyses were run as scripts, not through the run tracker.

## X1. Learned ranking of alert groups (`base_budget.csv`, `base_summary.json`, `base_importance.csv`)

26,479 alert groups; 309 labelled positive (1.2%).

Confirmatory hazards (of 17) flagged before their reference date when the top K alert groups of each month are read:

| Ranking | K=1 | 2 | 3 | 5 | 10 | 20 | 50 |
|---|---|---|---|---|---|---|---|
| p value | 2 | 3 | 3 | 3 | 4 | 6 | 7 |
| hospitals | 1 | 2 | 2 | 2 | 3 | 6 | 7 |
| gradient boosting, forward | 2 | 5 | 5 | 6 | 6 | 7 | 8 |
| logistic regression, forward | 2 | 4 | 5 | 5 | 6 | 6 | 8 |
| gradient boosting, leave one hazard out | 4 | 5 | 5 | 6 | 7 | 8 | 8 |

Flagged 12 or more months before: p value 1, 2, 2, 2, 2, 2, 4; gradient boosting forward 1, 3, 3, 3, 3, 4, 5; leave one hazard out 1, 2, 2, 3, 4, 5, 5.

- Forward models exist from 2002 (the first year with 20 positive alert groups in the past); earlier years keep the p-value ranking.
- Average precision of the group labels, forward protocol, weighted over years: gradient boosting 0.330, logistic regression 0.284, p-value ranking 0.154. This figure mostly reflects re-identifying hazards the model has already seen (their later alerts are positives in both training and test years).
- Mean average precision over 15 hazards with the hazard left out: 0.055. Generalisation to a hazard never seen is weak by this measure, although the budget table shows it still moves early alerts of unseen hazards up the monthly list.
- Permutation importance (forward protocol, gradient boosting), top features: months since the term was first seen 0.121, number of terms in the group 0.112, log rate ratio 0.063, number of hospitals 0.058, product-code entropy 0.052, share of the commonest product code 0.026, mean age 0.023, p value 0.021.

## X2. Deep text features (`base_deep_*`, `base_lsa_*`, `../../../../data/neiss/ext/kaggle_out/env.json`)

Encoder: all-MiniLM-L6-v2, frozen, 4,511,320 narratives encoded on a Kaggle Tesla T4 in 662.3 s at half precision. A local recomputation of 200 random narratives agrees with the Kaggle output (cosine similarity minimum 0.9998).

Gradient boosting, forward protocol, hazards flagged before reference at K = 1, 2, 3, 5, 10, 20, 50:
- structured features only: 2, 5, 5, 6, 6, 7, 8
- plus transformer features: 2, 5, 5, 6, 7, 7, 8
- plus 1997-1999 LSA features (hindsight control): 3, 4, 5, 6, 7, 7, 8

Leave one hazard out: structured 4, 5, 5, 6, 7, 8, 8; plus transformer 3, 4, 4, 5, 7, 8, 8; plus LSA 4, 4, 4, 5, 7, 8, 8.
Average precision, forward: 0.330, 0.324, 0.317. Mean average precision with the hazard left out: 0.055, 0.070, 0.054.

Reading: the two text features change the result by at most one hazard at any budget, in either direction. They do not improve the ranking. Because the pretrained features give no gain, the hindsight question does not arise for X2.

## X3. Semi-synthetic power study (`inject_summary.csv`, `inject_simulations.csv`, `inject_meta.json`)

14,000 simulated hazards, each a brand-new term. Probability of an alert within 12 months of the first case, by plateau (cases per month in the NEISS sample) and ramp (months to reach the plateau):

| Plateau | ramp 1 | 6 | 12 | 24 | 36 |
|---|---|---|---|---|---|
| 0.5 | 0.75 | 0.55 | 0.34 | 0.06 | 0.005 |
| 1 | 0.98 | 0.97 | 0.89 | 0.31 | 0.10 |
| 2 | 1.00 | 1.00 | 1.00 | 0.88 | 0.54 |
| 5 or more | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

- Median cumulative cases at the alert: 5 to 7 in every cell with a plateau of 5 or less (5 is the detector's minimum count); larger with faster, bigger hazards, where many cases arrive in the first month.
- Within 24 months the probability is at least 0.97 for a plateau of 1 with a ramp of 24 months or less, and 0.90 for a plateau of 0.5 with a ramp of 6 months or less.
- Reading: for a term that did not exist before, the detector alerts almost as soon as its minimum count allows. Sensitivity to new words is not the limit; the same sensitivity is what makes any new word with five cases an alert. The simulation covers new terms only; a hazard described with existing words (for example "magnet") must rise against a non-zero baseline and is harder.

## X4. Descriptive (`describe.md`, `fragmentation.csv`, `composition_by_year.csv`, `hazard_profiles.csv`)

- Fragmentation: the 17 hazards account for 236 alert terms in 187 alert groups; median 8 alert groups per hazard, maximum 38 (hoverboards, 54 distinct terms).
- Composition, 2000-2024: 26,386 alert groups; 1,695 (6.4%) consist only of terms never seen in the baseline window; 308 (1.17%) match a listed hazard.
- Narrative length: Spearman correlation across 25 calendar years between alert groups per year and mean narrative length, rho = 0.257 (p = 0.215); for alert groups made only of new terms, rho = -0.069 (p = 0.743). The first draft of the paper suggested that longer narratives generate alerts; these correlations do not support that, and the sentence is withdrawn.
- Clinical profile: all pediatric cases, median age 8.0 years, 33.9% under 5, 4.0% admitted or transferred. Ingestion and poisoning hazards concentrate in children under 5 (melatonin 97.4%, laundry detergent pods 89.6%, e-cigarettes and liquid nicotine 78.2%, hand sanitizer 78.1%, cannabis edibles 76.5%, water beads 72.8%) and two have high admission shares (cannabis edibles 48.3%, high-powered magnet sets 29.1%). Ride-on hazards affect older children (median age 9 to 13 years) with admission shares of 5.8% to 8.9%.

## X5. Semantic consolidation of alerts into topics (`topics.csv`)

Only an alert group that opens a new topic is read. Hazards flagged = an alert group matched to the hazard, dated before reference, opens a topic.

| Encoder | tau | New topics per year | Hazards flagged before reference (of 17) |
|---|---|---|---|
| none (every alert group read) | | 1,055.6 | 8 |
| lexical (same top term) | | 889.3 | 8 |
| transformer | 0.9 | 593.2 | 8 |
| transformer | 0.8 | 101.0 | 5 |
| transformer | 0.7 | 16.0 | 1 |
| transformer | 0.6 | 3.0 | 0 |
| transformer | 0.5 | 1.0 | 0 |
| LSA 1997-1999 | 0.9 | 856.5 | 7 |
| LSA 1997-1999 | 0.8 | 462.5 | 4 |
| LSA 1997-1999 | 0.7 | 152.3 | 1 |
| LSA 1997-1999 | 0.6 | 29.3 | 0 |
| LSA 1997-1999 | 0.5 | 6.7 | 0 |

- With the transformer at tau = 0.9 the workload falls by 44% (1,055.6 to 593.2) with all 8 early detections kept; at tau = 0.8 it falls by 90% and keeps 5 of 8.
- At about 100 alerts read per year, consolidation (5 hazards) does about as well as the p-value ranking at 120 per year (4 hazards) and less well than the learned ranking at 120 per year (6 hazards).
- The transformer dominates the 1997-1999 encoder at every comparable workload. The transformer has read text written after these hazards became known and is also a stronger encoder in general; this design cannot separate the two explanations.
- Consolidation and learned ranking were not combined; that combination was not in the protocol.

## What the extension changes in the overall reading

1. The open problem named by the planned study, ranking, is partly learnable from structured case-mix features: at 24 alerts read per year, 5 hazards are flagged early against 3 for the p-value ranking and 2 for product codes at 12 per year. No ranking reaches the 8 early detections below 600 alerts per year.
2. Deep text features did not improve the ranking, and semantic consolidation helps only at workloads far above the pre-set limit of 50 per year (at 101 per year, 5 hazards; at 16 per year, 1).
3. For genuinely new words the detector is already near its sensitivity limit, so future gains must come from ranking and consolidation, not from more sensitive tests.
4. None of this changes the planned verdicts: the pre-set limit of 50 alert groups per year with half the hazards flagged a year early is not met by any method here (learned ranking at 60 per year: 6 of 17 before reference, 3 of 17 a year early).
