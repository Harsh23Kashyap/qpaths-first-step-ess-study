# Findings

Paper: q-Paths: Generalizing the Geometric Annealing Path using Power Means (Masrani, Brekelmans, Bui, Nielsen, Galstyan, Ver Steeg, Wood; UAI 2021; arXiv 2107.00745v1). Code: the authors' repository at commit 6cdf838 (Apache-2.0). Setting: SMC tempering from the prior N(0, 5^2 I) to a Bayesian logistic regression posterior, 10^4 particles, fixed linear schedule with K = 10 temperatures, M = 1 and M = 5 Metropolis moves per temperature, error ERR = |log Z - ground truth|.

## Primary result

The rule tested (`fsess`) chooses q before the run, from the initial particles alone, so that the first q-path step (beta 0 to 1/9) keeps an effective sample size of N/2. It was compared with the q that the paper picks from a 20-point grid with the ground truth, and it had a higher error. On Pima, the mean log error ratio of `fsess` over the grid-selected q is 0.420 over 232 seed clusters (each cluster averages M = 1 and M = 5), 95 percent t interval 0.349 to 0.490, an error ratio of 1.52. The sealed target was an upper bound below ln 1.25 = 0.223 (a tie or a win). It was missed, and by the protocol's decision rule the result is a loss. 185 of 232 clusters differ by at least ln 1.25. The interval half-width is 0.070, inside the 0.15 precision floor, so the result is not inconclusive.

The first validation failed because 30 evaluation results had been computed and seen before the seal: grid and geometric runs at M = 1 on cohort seeds from the released-output replay, with log Z bit-identical to the evaluation runs (AMENDMENT-2.md). For the primary endpoint this covers the grid run at M = 1 in 9 of 232 Pima clusters. No `fsess` run and no M = 5 run was seen before the seal. Without those 9 clusters the primary is 0.417 over 223 clusters, interval 0.344 to 0.490, still a loss. A second, separately implemented validation passed 17 of 17 checks and rejected 11 of 11 planted corruptions. A clean rerun of all 2,336 runs matched the first run exactly: maximum log Z gap 0.0, the same primary mean and the same decision.

## Control beside it

Median ERR on Pima, 232 runs per cell:

| Arm | M = 1 | M = 5 |
|---|---|---|
| grid: released grid choice, q = 0.997931 | 10.27 | 4.36 |
| fsess: first-step ESS = N/2 | 12.89 | 7.83 |
| alg1: the paper's Algorithm 1, 100 restarts | 60.60 | 29.70 |
| geo: geometric path | 162.48 | 162.48 |

The grid control is more informed than the treatment: it was chosen with the ground truth it is scored against. The strongest equally informed control is `alg1`, which uses the same initial particles and nothing else. Against it, `fsess` has an error ratio of 0.20 on Pima (mean log ratio -1.609, interval -1.718 to -1.501, 232 clusters) and 1.63 on Sonar (0.491, interval 0.352 to 0.630, 60 clusters). Both `alg1` contrasts are results of this library environment only (AMENDMENT-1.md, and Limits below).

Mechanism. The construction check passed: the `fsess` median first-step ESS fraction on Pima is 0.5000 over 464 runs. The grid arm's median is 0.00027, about 2.7 of 10^4 particles, outside 0.4 to 0.6, so the rule had something to change. It removed the first-step collapse and still had 52 percent more error than the grid. Its median minimum ESS fraction over the 9 steps is 0.033 at M = 1, so the collapse moves to a later step. By the protocol's reading, first-step degeneracy is not what sets the error here.

Sonar, secondary, 60 clusters: `fsess` over grid has an error ratio of 1.25 (mean log ratio 0.226, interval 0.165 to 0.288), also a loss.

## What failed

- The hypothesis: `fsess` did not reach the grid's error on Pima or on Sonar.
- The baseline was not reproduced. In a replay of four Table 1 cells at the released seeds (10 runs per cell), the q-path cells at the released grid values came close (Pima median 10.76 against the released 10.77; Sonar 82.27 against 93.33). The geometric cells did not (Pima 161.09 against 79.02; Sonar 45.58 against 228.70). A per-run replay of 3 released Sonar Q-PATH (ESS) runs matched 0 of 3.
- The investigation ruled out seeding: the authors' seeding helper seeds NumPy and stdlib random, as our runner does, and the 3 runs gave the same values again. In a 2021-era stack built from pinned wheels (Python 3.8.20 under Rosetta, NumPy 1.19.5, SciPy 1.5.4, Numba 0.53.1), the 3 runs still missed the exact tolerance (0 of 3), but landed within 0.12 to 1.01 of the released log Z, against 235 to 381 in our sealed stack (Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, arm64). Which component matters was not isolated.
- The first validation record failed its exposure check, as stated under the primary result. It is kept unedited; `results/validation-disposition.json` names the second record as its replacement.

## Limits

- Difference in setup. The geometric and `alg1` arms are results of the sealed environment only, because near-geometric runs moved by 235 to 381 nats between the two library stacks. In this environment the geometric path collapses after the first step: in the development slice its log Z is bit-identical at M = 1 and M = 5 in 3 of 10 Pima seeds and 6 of 10 Sonar seeds, while the released geometric errors change with M. On Sonar the geometric path then has the lowest error of the four arms (grid over geo error ratio 3.71, `fsess` over geo 4.65, 60 clusters), where the paper's Table 1 has the grid below the geometric path. We read this as a library-stack difference in our setup, tested only on the 3 Sonar Q-PATH (ESS) runs, not as a statement about the paper's GEO rows. On Pima the paper's ordering holds here (grid over geo 0.037, 232 clusters).
- One schedule (fixed linear, K = 10), one particle count (10^4) and two datasets. Pima is the primary cohort; Sonar has 60 clusters.
- Only the released grid choices of q are used, not the paper's full 20-point grid.
- Ground truth is taken from the constants in the authors' code, not recomputed. Two released artifacts disagree on Pima's value (-391.494 in the code used for Table 1, -398.949 in the Figure 4 notebook).
- The validator recomputes errors, intervals and decisions from the raw run records; it does not re-derive the SMC estimates.
- The clean rerun used the same machine and environment, so it shows the runs are deterministic, not that they carry to another stack.
- Novelty of the rule was not searched at quick depth.

## Unrun

- A 2021-era replay of the four Table 1 cells (10 runs each). No script exists for it; `scripts/seedcheck_replay.py` covers only the 3 Sonar Q-PATH (ESS) runs.
- Any `fsess` or grid evaluation run in the 2021-era stack, so the primary loss is shown in the sealed stack only. No script exists.
- Isolating the library component (Python, NumPy, SciPy or CPU architecture), for example one pin changed at a time in the 2021-era stack. No script exists.
- The LIN-3 row and every adaptive-schedule row of Table 1.
- Recomputing the ground truth, and resolving the Pima ground-truth disagreement.
- A search for prior work on choosing q by a first-step ESS target.
