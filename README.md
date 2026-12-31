# Choosing q for q-paths from the first-step ESS: a replication and one extension

[Study website](https://harsh23kashyap.github.io/qpaths-first-step-ess-study/)

Built by Harsh Kashyap.

An independent study of q-Paths: Generalizing the Geometric Annealing Path using Power Means (Masrani, Brekelmans, Bui, Nielsen, Galstyan, Ver Steeg, Wood; UAI 2021; arXiv 2107.00745v1); not affiliated with or endorsed by its authors.

## What this is

A replay of the paper's SMC tempering experiment (Section 7.1, Table 1) on Bayesian logistic regression, using the authors' released code at commit 6cdf838, followed by one sealed experiment that tests a new rule for choosing q. It contains the run code, the sealed protocol and its two amendments, every run record, two validators, a clean rerun and a static website with a comparison bench.

## The question

The paper picks q from a 20-point grid using the ground truth. Can q instead be set before the run, from the initial particles alone, so that the first step the fixed schedule takes (beta 0 to 1/9) keeps an effective sample size of N/2? The rule is called `fsess`.

## Finding

On Pima the rule had a higher error than the grid-selected q: mean log error ratio 0.420 over 232 seed clusters (each cluster averages M = 1 and M = 5 Metropolis moves), 95 percent t interval 0.349 to 0.490, an error ratio of 1.52. The sealed target was an upper bound below ln 1.25 = 0.223 (a tie or a win), so it was missed and the result is a loss. On Sonar, 60 clusters, the error ratio is 1.25 (log interval 0.165 to 0.288), also a loss.

The construction check passed: the rule's median first-step ESS fraction is 0.5000 over 464 Pima runs, against 0.00027 for the grid q. Its median minimum ESS fraction over the 9 steps is 0.033 at M = 1, so the collapse moves to a later step.

The first validation failed because 30 evaluation results had been computed and seen before the seal, in the released-output replay (`AMENDMENT-2.md`). Without the 9 affected Pima clusters the primary result is 0.417 over 223 clusters, interval 0.344 to 0.490, still a loss. A second, separately implemented validation passed 17 of 17 checks and rejected 11 of 11 planted corruptions. A clean rerun of all 2,336 runs matched exactly (maximum log Z gap 0.0).

## Control

Median error ERR = |log Z - ground truth| on Pima, 232 runs per cell, 10^4 particles, fixed linear schedule with K = 10 temperatures:

| Arm | M = 1 | M = 5 |
|---|---|---|
| grid: released grid choice, q = 0.997931 | 10.27 | 4.36 |
| fsess: first-step ESS = N/2 | 12.89 | 7.83 |
| alg1: the paper's Algorithm 1, 100 restarts | 60.60 | 29.70 |
| geo: geometric path | 162.48 | 162.48 |

The grid control is more informed than the rule, because it was chosen with the ground truth it is scored against. The equally informed control is `alg1`, which uses the same initial particles: against it the rule's error ratio is 0.20 on Pima (232 clusters) and 1.63 on Sonar (60 clusters), in this library environment only.

## What was reproduced, extended and built

- Reproduced in part. Replaying four Table 1 cells at the released seeds (10 runs per cell), the q-path cells came close (Pima median 10.76 against the released 10.77; Sonar 82.27 against 93.33) and the geometric cells did not (Pima 161.09 against 79.02; Sonar 45.58 against 228.70). On 3 released Sonar runs a 2021-era library stack lands within 0.12 to 1.01 of the released log Z, against 235 to 381 for the current stack. See `BASELINE_FIDELITY.md` and `AMENDMENT-1.md`.
- Extended and measured: the `fsess` rule against the grid q, Algorithm 1 and the geometric path, 2,336 runs in 16 cells (`PROTOCOL.md`, `results/eval/run-1/`).
- Built: a static site with the result, the methods and limits, and a comparison bench that sets two measured contrasts side by side with their evidence and exports the comparison as JSON (`website/`).

## Install

Needs uv 0.11 or later, git and Node 20 or later; CPU only. Fetch the authors' code at the pinned commit (Apache-2.0) and build the locked environment:

```
git clone https://github.com/vmasrani/qpaths_uai_2021 private/code/qpaths
git -C private/code/qpaths checkout 6cdf83828845f13b20d8d8ae91035b01520d284a
cd environment && UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen --python 3.12 && cd ..
```

The run code in `src/` and the tests import a small integrity helper (`prt`: seal checks, write-once files, receipts) from `../../toolkit`, which is not part of this repository. The validators and the site build do not need it.

## Run the tests, validators and rerun

```
environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests/
environment/.venv/bin/python validate/validate_amendment2.py results/eval/run-1 src/eval_plan.json AMENDMENT-2.md <new output json>
environment/.venv/bin/python validate/compare_rerun.py results/eval/run-1 results/eval/rerun-1 src/eval_plan.json <new output json> "<rerun command>"
```

The full evaluation takes about 28 minutes on a laptop CPU: `environment/.venv/bin/python src/run_plan.py <plan json>`, with a plan whose `out_dir` does not exist yet (the driver refuses to overwrite). The sealed plan is `src/eval_plan.json`; the rerun plan is `results/plans/eval-rerun-1.json`.

## Build and preview the site

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the path the host serves the site under (default `./`). The bench export can be checked with `python3 website/tools/check_export.py <export.json>`.

## Evidence labels

Each claim in `CLAIMS.md` and `claims.json` carries one label: `actual local execution` (run here), `clean rerun` (run here and matched by a fresh rerun), `separately implemented local validation`, `released-output replay` (compared with the authors' released outputs), `authored diagnostic` (a script written to explain a discrepancy) or `unrun`.

## Limits

- The geometric and `alg1` contrasts are results of this library environment only (Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, arm64): near-geometric runs moved by 235 to 381 nats between the two stacks, and which component causes it was not isolated.
- In this environment the geometric path has the lowest error on Sonar (grid over geo error ratio 3.71, 60 clusters), where Table 1 has the grid lower. We read this as a difference in library setup, not as a statement about the paper's rows.
- No `fsess` or grid evaluation run was made in the 2021-era stack, so the loss is shown in the current stack only.
- One schedule (fixed linear, K = 10), one particle count and two datasets; only the released grid choices of q, not the full 20-point grid.
- Ground truth comes from the constants in the authors' code. Two released artifacts disagree on Pima's value (-391.494 and -398.949).
- Not run: the LIN-3 and adaptive-schedule rows, a recomputed ground truth, and a search for prior work on this rule.

## Licenses and credits

Our code is under the MIT License (`LICENSE`). The paper is CC BY 4.0. The authors' code is Apache-2.0 and the particles library it vendors is MIT; neither is copied into this repository. Data sources and licenses are in `DATA_AND_LICENSES.md`, credits in `THIRD_PARTY_NOTICES.md`.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
