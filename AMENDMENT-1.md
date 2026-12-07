# Amendment 1: baseline investigation before the evaluation

Written on 2026-12-02 after the seal and before any evaluation run. It adds to PROTOCOL.md (Failure handling, baseline block) and edits no sealed file. The seal check passed before this file was written. No evaluation seed (1 to 1000) was run by the investigation; it used only the released seeds 0, 20 and 40.

## Seeding check (Failure handling, item 1)

- The helper's `seed_all` was read inside `private/` only, in the version of 2021-05-19 (commit 66dede7) and the current head (618f489). Both call `np.random.seed(seed)` and `random.seed(seed)`, then seed torch. The SMC code draws only from NumPy's global state, so this is the seeding the sealed runner already uses.
- Retry of the per-run replay of the 3 released Sonar Q-PATH (ESS) runs (M = 1, 500 restarts, seeds 0, 20, 40) with `scripts/seedcheck_replay.py`, which follows the upstream run loop line by line (driver `scripts/investigate.py`, output `results/baseline/investigation-1/`, one receipt per stack). The log Z values equal those of the first replay to every printed digit. 0 of 3 runs are within the tolerance. Seeding is not the cause.

## Older library stack (Failure handling, item 2)

Same script in a stack built from pinned wheels only: Python 3.8.20 (x86_64, run under Rosetta on this arm64 laptop), NumPy 1.19.5, SciPy 1.5.4, Numba 0.53.1, tqdm 4.61.2 (`private/env-2021`, setup log `private/env-2021-setup.log`).

| Seed | Released log Z | 2021-era stack | Sealed stack (NumPy 2.5.5, SciPy 1.18.1) |
|---|---|---|---|
| 0 | -288.771 | -289.351 | -53.355 |
| 20 | -431.738 | -430.733 | -51.096 |
| 40 | -349.548 | -349.664 | -107.107 |

- Learned code delta, released against the 2021-era stack: 4.053348 vs 4.253949, 3.729533 vs 4.094029, 4.345138 vs 4.345120.
- First-step ESS for seed 0: 3.065 particles of 10^4 in the 2021-era stack, 3.07 released, 1.655 in the sealed stack.
- Verdict: the per-run replay still fails the exact tolerance in both stacks (0 of 3 each). The 2021-era stack lands within 0.12 to 1.01 of each released log Z; the sealed stack is 235 to 381 away. The library stack accounts for the size of the discrepancy in these near-geometric runs. Which component matters (Python, NumPy, SciPy or the CPU architecture) was not isolated.

## Start conditions

PROTOCOL.md allows the evaluation only if the Pima grid cell still reproduces and the Pima ordering holds. The sealed environment is unchanged since the first replay, where the Pima grid cell gave a median error of 10.76 against the released 10.77 and the Pima ordering held (GEO / GRID 15.0, released 7.3). Both conditions hold, so the evaluation runs in the sealed environment as planned.

## Changes to the claims

- Unchanged: the primary endpoint, the arms, the seeds, the analysis and the decision rule.
- The `geo` and `alg1` arms are results of the sealed environment only. Their contrasts (fsess vs geo, grid vs geo, alg1 vs geo, fsess vs alg1) are reported as secondary measures of this environment and are not presented as statements about the paper's GEO or Q-PATH (ESS) rows, because near-geometric runs changed by 235 to 381 nats between the two library stacks.
- The Sonar ordering reversal seen in the baseline is attributed to the library stack as a candidate only. The 2021-era stack was tested on the 3 Sonar Q-PATH (ESS) runs, not on the GEO or GRID cells.

## Unrun

- A 2021-era replay of the four Table 1 cells (Pima and Sonar, GEO and GRID, 43 runs): `scripts/seedcheck_replay.py` covers only the Sonar Q-PATH (ESS) runs, and a cell version for the 2021-era stack was not written.
- Isolating the library component (Python, NumPy, SciPy or the CPU architecture), for example by changing one pin at a time in the 2021-era stack.
