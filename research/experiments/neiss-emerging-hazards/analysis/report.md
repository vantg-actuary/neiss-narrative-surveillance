# Results: A retrospective benchmark shows whether text-based emergence detection on NEISS narratives would have flagged known pediatric product hazards before official action

Every number in this file is copied from `summary.md`, `tables.md`, `plan_rules.md`, `explore_budget.md`, `explore_references.md` or the run records. The plan's unit is the hazard and each arm has one deterministic run. The analysis tool works on seeds, so it could evaluate only C2 as planned (exact McNemar test over hazards); for C0, C1, C3 and C4 it reports "undetermined" or a nearest-form verdict, and the planned statistics are computed by `analysis/plan_rules.py` and stated here as computed outside the tool.

## Verdicts
All verdicts are reported as exploratory, for three reasons taken together: the tool marks every entry as departing from the plan's unit; the specification was amended once after the lock (a file name and restored rule text, no threshold); and the comparison had been read before the lock (results-note.md was written first). In addition, the burden of A1 was seen before the plan was frozen.

- **C0 (premise), supports.** The term detector flagged the development hazard, kick scooters, before its reference date (detected_before = 1). Tool: supports.
- **C1 (main), counts against.** Rule: recall_12m >= 0.50 with at most 10 alert groups per year supports; fewer than 3 hazards detected before reference, or more than 50 alert groups per year, counts against. Result: recall_12m = 5 of 17 = 0.2941, 95% exact interval [0.1031, 0.5596]; 8 hazards detected before reference; 1055.6 alert groups per year. The burden is above 50. Computed outside the tool; the tool gives "undetermined" because one run per arm has no interval.
- **C2 (main), inconclusive.** Rule: a difference of at least 4 hazards with exact two-sided sign test p <= 0.025 supports; a difference of 0 or less counts against. Result: A1 0.4706 against A2 0.1176 over 17 hazards, 6 hazards flagged before reference only by A1 and 0 only by A2, McNemar exact p = 0.031 (plan_rules.py: 0.0312); 95% bootstrap interval of the difference in proportions [0.1765, 0.5882], widened for the two main claims [0.0575, 0.6484]. The difference of 6 hazards exceeds 4 but the p value is above 0.025. Inconclusive is not "no effect": the interval excludes zero and the study had 17 hazards, so it needed 7 discordant hazards in one direction to meet the rule.
- **C3 (mechanism), inconclusive, and moot.** Without multiplicity control the burden is 1585.3 against 1055.6, a ratio of 1.50, but the detector then flags 10 hazards before reference against 8, so A1 loses 2, more than the 1 the rule allows: inconclusive for that component. Without the hospital rule the burden is 1171.9, a ratio of 1.11, below 1.2: counts against that component. No main claim was supported, so there is no gain for this claim to explain.
- **C4 (scope), supports, and moot for the same reason.** With alerts dated at the assumed public release, recall_before = 6 of 17 = 0.3529, 95% exact interval [0.1421, 0.6167], above the 0.25 of the rule. Computed outside the tool.

## What the results show
- In this benchmark of 17 known pediatric product hazards, monitoring words in emergency department narratives flagged 8 before the first recall, Federal Register document or PubMed title, with a median lead of 31.1 months among those 8. Monitoring product codes with the same test flagged 2.
- The cost is the review burden: 1055.6 alert groups per year for the term detector against 12.2 for product codes. No single-threshold variant in the sensitivity runs brought the term detector below 658.9 alert groups per year.
- The statistical test does not add detections over a naive ratio rule: the naive rule flagged 10 before reference (7 of them 12 or more months before) at 2002.9 alert groups per year. The test and multiplicity control lower the burden, at the price of 2 detections.
- The scope is this hazard list, these reference dates, patients under 18 in NEISS, and one fixed detector configuration.

## What they do not show
- They do not show that narrative monitoring is usable as specified: C1 counts against on burden.
- They do not establish that terms beat product codes: C2 is inconclusive at the planned level. With 17 hazards the comparison could only meet the rule with 7 or more discordant hazards all in one direction.
- "Alert groups per year" is a workload, not a false-alert rate. Alerts matching no listed hazard were not reviewed and some may be real hazards. Precision is unknown.
- Lead times are relative to three document sources only. An earlier press release, poison-centre alert or news report would shorten them.
- Several detections are doubtful as detections of the named hazard. Figure F1 shows why: for high-powered magnet sets the first alert (2005) precedes the product wave by years and probably reflects earlier magnetic toys; for electric scooters the reference (2004) and the alert (2001) both precede the injury wave of the late 2010s. Conversely water beads, cannabis edibles and electric bicycles have reference documents years before their injury waves, so no detector could "precede" them. The benchmark's definition of a reference date, not only the detector, drives these outcomes.
- Four hazards have very few matching narratives (gel blasters, caster boards, inclined infant sleepers, drones); the detector's failure on the first three says little about method.
- No detector based on embeddings or a language model was run.

## Deviations and caveats
- The burden of A1 was visible in the sanity run before the freeze (plan.md, Threats). The thresholds were not changed, but the burden part of C1 was not blind.
- The specification was amended once after the first lock: the per-hazard file for C2 became a 0/1 copy of the recorded file, and the rule text of four claims was restored to the plan's wording. No threshold, metric, arm or test changed.
- The comparison was read before the analysis lock (results-note.md). The rules are the frozen plan's and were transcribed without change.
- One run was retried for an infrastructure reason (interpreter path); no other retries.
- The hazard list and the reference dates were assembled without independent clinical review. H16 is excluded for lack of a retrievable document, H13 because its reference predates the data.
- The public release date in C4 is an assumption.
- No novelty check has been run.

## Exploratory findings
Three things were looked at beyond the plan; all are exploratory and were computed after the planned results were known.
1. Review budget (`explore_budget.md`): keeping only the top-ranked alert groups each month, ranked by smallest p value, the term detector flags 2 hazards before reference at 12.0 groups per year, 3 at 24.0 to 60.0, 4 at 120.0, 6 at 240.0 and 7 at 598.7. Ranked by number of hospitals it flags 1, 2, 2, 2, 3, 6 and 7 at the same budgets. At a burden equal to the product-code detector (12.0 against 12.2 groups per year) the term detector flags the same number of hazards, 2. Two rankings and seven budgets were computed and all are reported. The experiment that would test this: a new hazard list, with the ranking and budget fixed in advance.
2. Reference definition (`explore_references.md`): against the first recall or Federal Register document only (10 hazards have one) the term detector flags 5 before and product codes 2; against the first PubMed title only (16 hazards) 8 and 2. The ordering of the two detectors does not depend on which of the three reference definitions is used.
3. Alerts per calendar year (Figure F2, `fig_F2_burden.csv`): the term detector's alert groups peak in 2018 to 2021, the years in which mean narrative length rose (execution.md), which suggests that changes in how narratives are written generate alerts. Not tested.

## Tables and figures
- `tables.md` / `tables.tex`: every arm's metrics with the run behind each cell (one run per arm; no spread exists).
- `plan_rules.md`: the plan's rules with exact intervals; carries C0, C1, C3, C4.
- `summary.md`: the tool's verdicts; carries C2.
- `fig_F1_hazards.pdf`: cases per year matching each of the 17 hazards, the reference date (dashed line) and the first term-detector alert (triangle). Caption must say that counts are unweighted NEISS cases under 18 and that the lead in each title is in months, negative when the alert came after the reference.
- `fig_F2_burden.pdf`: alert groups per calendar year for A1, A3 and A2, one panel each with its own scale.
- `explore_budget.md`, `explore_references.md`: exploratory tables.

## Reproducibility
Data files with SHA-256 in `data/neiss/reference/download_log.tsv` and `data/neiss/raw/download_log.tsv`; environment in `requirements.lock.txt`; run outputs under `runs/`; per-run metrics in `results.csv`. Rebuild: `code/neiss/etl.py`, `check_table.py`, `build_counts.py`, then `code/neiss/run_detector.py` for each arm in `arms.csv`, then `analysis/make_binary.py`, `analysis/plan_rules.py`, `analysis/explore_budget.py`, `analysis/explore_references.py`, `analysis/make_figures.py`.
