# Verdicts

Generated on 2026-10-12T20:07:00-05:00 from results.csv (f8ae3c955e88) and analysis.json (locked 2026-10-12T20:06:46-05:00). Do not edit: change analysis.json, `lock --amend`, and run it again.

**The analysis was amended after its lock:**
- 2026-10-12T20:07:00-05:00: C2 per-example file changed to hazards_binary.csv, a 0/1 copy of hazards_scored.csv, because the tool needs numeric scores; rule_text of C0, C1, C3, C4 restored to the unchanged text of claims.csv (a transcription note had been appended). No threshold, metric, arm or test changed. (changed: C0, C1, C2, C3, C4)

Confirmatory family: C1, C2 (2 test(s), Holm correction at alpha 0.05). Everything else is exploratory.

## C0: supports (exploratory)
Claim: The pipeline sees a known emergence: the term detector alerts on lightweight kick scooters (H08) in 2000, before the first documented reference date for that hazard
Rule in the plan: detected_before = 1 supports; detected_any = 0 counts against and stops the study until the pipeline is debugged; an alert after the reference date is inconclusive and is investigated before E2
Rule as applied: supports when `gain > 0`; counts against when `gain < 0`; otherwise inconclusive. Metric test/recall_before, two-sample, test none, t interval at 0.95.
- **C0 on D0: supports** (exploratory). A1 1.00 (std n/a, n = 1) against B0 0.25 (std n/a, n = 1): difference +0.75; no interval (fewer than 2 runs in an arm, or no spread).
  - a run of A1 beats a run of B0 with probability 1.00.
  - exploratory because: analysis.json departs from the plan (design two-sample replicates over seeds, claims.csv says the unit is datasets); the plan does not make it a main claim (premise); its analysis was amended after the lock.

## C1: undetermined (exploratory)
Claim: The term burst detector flags at least half of the confirmatory hazards 12 or more months before their documented reference date, at a burden a person could review
Rule in the plan: recall_12m >= 0.50 with alert_groups_per_year <= 10 supports; fewer than 3 hazards detected before reference or alert_groups_per_year > 50 counts against; anything between is inconclusive and reported as such
Rule as applied: supports when `gain >= 0`; counts against when `gain < 0 and hi < 0`; otherwise inconclusive. Metric test/recall_12m, two-sample, test none, t interval at 0.95.
- **C1 on D1: undetermined** (exploratory). A1 0.29 (std n/a, n = 1) against B0 0.50 (std n/a, n = 1): difference -0.21; no interval (fewer than 2 runs in an arm, or no spread).
  - a run of A1 beats a run of B0 with probability 0.00.
  - note: the rule needs a value that does not exist (an interval or p value needs 2 or more runs per arm).
  - exploratory because: analysis.json departs from the plan (design two-sample replicates over seeds, claims.csv says the unit is datasets); its analysis was amended after the lock.

## C2: inconclusive (exploratory)
Claim: Narrative terms detect more of the confirmatory hazards before their reference date than product codes do
Rule in the plan: difference >= 4 hazards with exact two-sided sign test p <= 0.025 supports; difference <= 0 counts against; between is inconclusive
Rule as applied: supports when `gain * n >= 4 and p <= 0.025`; counts against when `gain <= 0`; otherwise inconclusive. Metric test/n_detected_before, examples, test mcnemar, bootstrap interval at 0.95.
- **C2 on D1: inconclusive** (exploratory). A1 0.4706 against A2 0.1176 over 17 examples: difference +0.3529; 95% bootstrap interval of the gain [0.1765, 0.5882]; adjusted for the family's 2 tests [0.0575, 0.6484]; mcnemar p = 0.031.
  - with these examples and this spread a true difference of 0.4004 would be detected 80% of the time; that is more than the rule's 0.025: the comparison could not reliably detect the effect it was after.
  - note: McNemar's exact test: 6 example(s) only A1 gets right, 0 only A2.
  - exploratory because: analysis.json departs from the plan (design examples replicates over examples, claims.csv says the unit is datasets); its analysis was amended after the lock.
  - inconclusive is not "no effect": the interval says which effects remain possible.
  - the plan, if the claim is not supported: conclude that coded fields suffice or that the list is too small to tell and say which

## C3: inconclusive (exploratory) - moot
Claim: Multiplicity control and the multi-hospital requirement cut the review burden without losing detections
Rule in the plan: A5 or A6 burden at least 2 times the A1 burden with A1 losing at most 1 detected hazard supports; burden ratio below 1.2 counts against; between is inconclusive
Rule as applied: supports when `gain >= mean`; counts against when `gain < (1.2 - 1) * mean`; otherwise inconclusive. Metric test/alert_groups_per_year, two-sample, test none, t interval at 0.95.
- **C3 on D1: inconclusive** (exploratory). A1 1055.6 (std n/a, n = 1) against A5 1585.3 (std n/a, n = 1): difference -529.6; no interval (fewer than 2 runs in an arm, or no spread).
  - a run of A1 beats a run of A5 with probability 1.00.
  - note: no main claim was supported, so there is no gain for this claim to explain or delimit: its verdict is moot and is reported as such.
  - exploratory because: analysis.json departs from the plan (design two-sample replicates over seeds, claims.csv says the unit is datasets); the plan does not make it a main claim (mechanism); its analysis was amended after the lock.
  - inconclusive is not "no effect": the interval says which effects remain possible.
  - the plan, if the claim is not supported: drop the component from the recommended detector

## C4: undetermined (exploratory) - moot
Claim: The result survives the public release delay: with alerts dated at the public release of each annual file, the term detector still flags hazards before their reference date
Rule in the plan: recall_before >= 0.25 supports; fewer than 2 hazards counts against; between is inconclusive
Rule as applied: supports when `gain >= 0`; counts against when `gain < 0 and hi < 0`; otherwise inconclusive. Metric test/recall_before, two-sample, test none, t interval at 0.95.
- **C4 on D2: undetermined** (exploratory). A1 0.35 (std n/a, n = 1) against B0 0.25 (std n/a, n = 1): difference +0.10; no interval (fewer than 2 runs in an arm, or no spread).
  - a run of A1 beats a run of B0 with probability 1.00.
  - note: the rule needs a value that does not exist (an interval or p value needs 2 or more runs per arm).
  - note: no main claim was supported, so there is no gain for this claim to explain or delimit: its verdict is moot and is reported as such.
  - exploratory because: analysis.json departs from the plan (design two-sample replicates over seeds, claims.csv says the unit is datasets); the plan does not make it a main claim (scope); its analysis was amended after the lock.

