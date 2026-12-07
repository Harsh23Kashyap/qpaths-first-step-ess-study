# Claims

Every sentence and number meant for the site or the email, with its evidence label and evidence files. `claims.json` holds the same list with the display values the site check reads.

## C1

Setting: Bayesian logistic regression on Pima (768 rows) and Sonar (208 rows), 10^4 particles, a fixed linear schedule with 10 temperatures, and M = 1 or M = 5 Metropolis moves per temperature.

- Label: actual local execution
- Evidence: `PROTOCOL.md#Data`; `PROTOCOL.md#Methods`; `src/eval_plan.json`
- Display values: 768, 208, 10^4, 10, 1, 5

## C2

On Pima, a rule that picks q from the first step's effective sample size had a higher error than the grid-selected q: mean log error ratio 0.420 over 232 seed clusters, 95 percent interval 0.349 to 0.490, an error ratio of 1.52.

- Label: clean rerun
- Evidence: `results/eval/run-1/analysis.json#/contrasts/primary fsess vs grid`; `results/amendment-2-validation.json#/recomputed/primary_endpoint`; `results/rerun.json#/primary`
- Display values: 0.420, 232, 95, 0.349, 0.490, 1.52

## C3

The sealed target was an upper bound below ln 1.25 = 0.223. It was missed, and by the protocol's decision rule the result is a loss.

- Label: clean rerun
- Evidence: `PROTOCOL.md#Primary endpoint`; `results/eval/run-1/analysis.json#/contrasts/primary fsess vs grid/decision`; `results/rerun.json#/primary/decision_rerun`
- Display values: 1.25, 0.223

## C4

185 of 232 clusters differ by at least ln 1.25, and the interval half-width is 0.070, inside the 0.15 precision floor.

- Label: clean rerun
- Evidence: `results/eval/run-1/analysis.json#/contrasts/primary fsess vs grid/n_discordant`; `results/amendment-2-validation.json#/checks`; `PROTOCOL.md#Analysis plan`
- Display values: 185, 232, 1.25, 0.070, 0.15

## C5

Median error on Pima at M = 1 and M = 5: grid 10.27 and 4.36, the rule 12.89 and 7.83, the paper's Algorithm 1 60.60 and 29.70, the geometric path 162.48 and 162.48 (232 runs per cell).

- Label: clean rerun
- Evidence: `results/eval/run-1/analysis.json#/cells`; `results/rerun.json`
- Display values: 1, 5, 10.27, 4.36, 12.89, 7.83, 60.60, 29.70, 162.48, 232

## C6

Against the paper's Algorithm 1, which uses the same initial particles, the rule's error ratio is 0.20 on Pima (232 clusters) and 1.63 on Sonar (60 clusters), in this library environment only.

- Label: clean rerun
- Evidence: `results/eval/run-1/analysis.json#/contrasts/fsess vs alg1 pima`; `results/eval/run-1/analysis.json#/contrasts/fsess vs alg1 sonar`; `AMENDMENT-1.md#Changes to the claims`
- Display values: 1, 0.20, 232, 1.63, 60

## C7

The rule held the median first-step ESS fraction at 0.5000 over 464 Pima runs, against 0.00027 for the grid q, but its median minimum ESS fraction over the 9 steps was 0.033 at M = 1, so the collapse moved to a later step.

- Label: clean rerun
- Evidence: `results/eval/run-1/analysis.json#/cells/pima M1 fsess`; `results/eval/run-1/analysis.json#/cells/pima M1 q:2.6842105263157894`; `results/amendment-2-validation.json#/checks`
- Display values: 0.5000, 464, 0.00027, 9, 0.033, 1

## C8

On Sonar (60 clusters) the rule's error ratio over the grid q is 1.25, with the log ratio's 95 percent interval at 0.165 to 0.288.

- Label: clean rerun
- Evidence: `results/eval/run-1/analysis.json#/contrasts/fsess vs grid sonar`
- Display values: 60, 1.25, 95, 0.165, 0.288

## C9

The first validation failed because 30 evaluation results had been computed and seen before the seal. Without the 9 affected Pima clusters the result is 0.417 over 223 clusters, interval 0.344 to 0.490, still a loss.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/passed`; `AMENDMENT-2.md#What happened`; `results/amendment-2-validation.json#/recomputed/without_exposed_clusters/primary fsess vs grid`
- Display values: 30, 9, 0.417, 223, 0.344, 0.490

## C10

A second validation passed 17 of 17 checks and rejected 11 of 11 planted corruptions.

- Label: separately implemented local validation
- Evidence: `results/amendment-2-validation.json#/checks`; `results/amendment-2-validation.json#/corruption_tests`; `results/validation-disposition.json`
- Display values: 17, 11

## C11

A clean rerun of all 2,336 runs matched exactly, with a maximum log Z gap of 0.0.

- Label: clean rerun
- Evidence: `results/rerun.json#/n_runs_compared`; `results/rerun.json#/max_log_z_gap`; `results/rerun.json#/matched`
- Display values: 2,336, 0.0

## C12

Replaying four Table 1 cells at the released seeds, the q-path cells came close (Pima 10.76 against 10.77; Sonar 82.27 against 93.33) and the geometric cells did not (Pima 161.09 against 79.02; Sonar 45.58 against 228.70).

- Label: released-output replay
- Evidence: `results/baseline/replay-1/summary.json#/cells`; `BASELINE_FIDELITY.md#Verdict`
- Display values: 1, 10.76, 10.77, 82.27, 93.33, 161.09, 79.02, 45.58, 228.70

## C13

In a 2021-era library stack, 3 released Sonar runs landed within 0.12 to 1.01 of the released log Z, against 235 to 381 in the current stack; which component matters was not isolated.

- Label: authored diagnostic
- Evidence: `results/baseline/investigation-1/summary.json#/stacks`; `AMENDMENT-1.md#Older library stack (Failure handling, item 2)`
- Display values: 2021, 3, 0.12, 1.01, 235, 381

## C14

In this environment the geometric path has the lowest error on Sonar (grid over geometric error ratio 3.71, 60 clusters), where the paper's Table 1 has the grid lower; we read this as a difference in library setup, not a statement about the paper's rows.

- Label: clean rerun
- Evidence: `results/eval/run-1/analysis.json#/contrasts/grid vs geo sonar`; `AMENDMENT-1.md#Changes to the claims`
- Display values: 3.71, 60, 1

## C15

Not run: a 2021-era replay of the four Table 1 cells, isolating the library component, the LIN-3 and adaptive-schedule rows, and recomputing the ground truth.

- Label: unrun
- Evidence: `AMENDMENT-1.md#Unrun`; `PROTOCOL.md#Unrun`
- Display values: 2021, 1, 3
