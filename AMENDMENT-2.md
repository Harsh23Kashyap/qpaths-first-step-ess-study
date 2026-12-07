# Amendment 2: evaluation-cohort seeds run before the evaluation

Written on 2026-12-02 by the validation stage, after the evaluation (`results/eval/run-1`) and after the first validation record, `results/extension-validation.json`, failed its exposure check. That record is kept as it is. This file edits no sealed file and no result; it corrects four statements and adds one sensitivity report.

## What happened

The released-output replay (`results/plans/replay-1.json`, before the seal) ran released seeds between 0 and 180. Some of them fall inside the evaluation cohort (Pima seeds 1 to 232, Sonar seeds 1 to 60). At M = 1 the replay arm `released:fixed:<d>` is the same computation as the evaluation arms `q:<d>` and `geo`: 30 replay runs have a log Z bit-identical to an evaluation run, and all replay outputs were looked at before the seal (exposure ledger, replay row). Six more runs used Sonar cohort seeds 20 and 40 with the released Q-PATH (ESS) setting (Algorithm 1 with 500 restarts): 2 in the replay and 4 in the baseline investigation, which ran after the seal and before the evaluation. No evaluation run equals any of these 6.

The full list, 36 runs, all at M = 1. `validate/validate_amendment2.py` reads this table and checks that it equals the runs found in `results/baseline/` and `results/dev/`, run by run.

| File | Dataset | M | Seeds | Equal evaluation arm |
|---|---|---|---|---|
| `results/baseline/replay-1/pima-M1-released_fixed_2.6842105263157894.jsonl` | pima | 1 | 2, 5, 8, 10, 13, 16, 18, 21, 24 | `q:2.6842105263157894` |
| `results/baseline/replay-1/pima-M1-released_fixed_20.jsonl` | pima | 1 | 20, 40, 60, 80, 100, 120, 140, 160, 180 | `geo` |
| `results/baseline/replay-1/sonar-M1-released_fixed_2.473684210526316.jsonl` | sonar | 1 | 2, 4, 7, 9, 12, 14, 17, 19, 22 | `q:2.473684210526316` |
| `results/baseline/replay-1/sonar-M1-released_fixed_20.jsonl` | sonar | 1 | 20, 40, 60 | `geo` |
| `results/baseline/replay-1/sonar-M1-released_q_init_fixed_beta_20.jsonl` | sonar | 1 | 20, 40 | none |
| `results/baseline/investigation-1/current.jsonl` | sonar | 1 | 20, 40 | none |
| `results/baseline/investigation-1/stack-2021.jsonl` | sonar | 1 | 20, 40 | none |

Not exposed: no `fsess` or `alg1` evaluation run has an earlier equal run, and no M = 5 run does. The timing probe used seeds 9998 and 9999 and the development slice 9001 to 9010, all outside the cohort. For the primary endpoint, the treatment arm was never seen; the grid result at M = 1 was seen for 9 of the 232 Pima clusters.

## Corrections

- PROTOCOL.md, Status at registration: "Nothing in the evaluation cohort (seeds 1 to 232) has been run by any arm" is wrong. Before the seal, 18 Pima seeds and 12 Sonar seeds had a grid or geo result at M = 1, the rows above with an equal evaluation arm.
- PROTOCOL.md, Evaluation cohort: "None of these are evaluation seeds", said of the released-seed replay (seeds 0 to 180), is wrong for the seeds in the table.
- `results/exposure-ledger.md`, last line: "Evaluation seeds 1 to 1000 were not run by any arm before the seal" is wrong in the same way. The ledger's replay row (seeds 0 to 180, all outputs) is correct.
- AMENDMENT-1.md: "No evaluation seed (1 to 1000) was run by the investigation" is wrong for Sonar seeds 20 and 40.

## Changes to the claims

- Unchanged: the primary endpoint, the arms, the seeds, the analysis and the decision rule. The evaluation run and its analysis are not rerun or edited.
- Added: every contrast is also reported without the clusters in which either arm has an exposed run. The primary is reported both ways.
- Sensitivity, recomputed by `validate/validate_amendment2.py` (record `results/amendment-2-validation.json`). Mean of the cluster log error ratio, first arm over second; the decision uses the protocol's rule with the first arm as the treatment. All 10 decisions are unchanged.

| Contrast | Clusters removed | All clusters: n, mean, decision | Without them: n, mean, 95 percent interval, decision |
|---|---|---|---|
| Primary, fsess vs grid, Pima | 9 | 232, 0.420, loss | 223, 0.417, 0.344 to 0.490, loss |
| fsess vs alg1, Pima | 0 | 232, -1.609, win | unchanged |
| fsess vs alg1, Sonar | 0 | 60, 0.491, loss | unchanged |
| fsess vs geo, Pima | 9 | 232, -2.868, win | 223, -2.866, -2.911 to -2.820, win |
| fsess vs geo, Sonar | 3 | 60, 1.538, loss | 57, 1.578, 1.293 to 1.863, loss |
| grid vs geo, Pima | 18 | 232, -3.288, win | 214, -3.292, -3.366 to -3.218, win |
| grid vs geo, Sonar | 12 | 60, 1.312, loss | 48, 1.292, 0.958 to 1.626, loss |
| alg1 vs geo, Pima | 9 | 232, -1.259, win | 223, -1.260, -1.350 to -1.170, win |
| alg1 vs geo, Sonar | 3 | 60, 1.047, loss | 57, 1.077, 0.764 to 1.390, loss |
| fsess vs grid, Sonar | 9 | 60, 0.226, loss | 51, 0.235, 0.164 to 0.307, loss |

The geo and alg1 contrasts stay sealed-environment results only (AMENDMENT-1).

## Validation records

- `results/extension-validation.json`: the first validation, failed (exposure check), never edited.
- `results/amendment-2-validation.json`: the same checks on the same run directory, with the exposure check replaced by the two checks against the table above, and its own corruption tests.
- `results/validation-disposition.json`: names the first record as superseded by the second because of this amendment.

One edit after the second record was written: the alg1 vs geo, Sonar, upper bound in the sensitivity table read 1.391 and now reads 1.390 (the recorded value is 1.39048). The run table that the validator reads did not change, so the AMENDMENT-2.md hash inside `results/amendment-2-validation.json` is that of the text before this edit.
