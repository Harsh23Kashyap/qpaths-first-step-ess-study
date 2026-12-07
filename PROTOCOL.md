# Protocol: a pre-run ESS rule for q against the grid-selected q (q-path SMC, fixed linear schedule)

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal`. Blocked: the baseline verdict is "not reproduced" (BASELINE_FIDELITY.md). By the rule fixed before the baseline, the evaluation does not start until the discrepancy is investigated and the result is recorded in `AMENDMENT-1.md` (see Failure handling). The runner refuses phase `eval` while `AMENDMENT-1.md` is absent. Nothing in the evaluation cohort (seeds 1 to 232) has been run by any arm.

## Question

Can q be chosen before the run, from the initial prior particles alone, so that q-path SMC tempering on the fixed linear schedule reaches the log marginal likelihood error of the q that the paper picks from a 20-point grid with the ground truth?

## Hypothesis

On Pima with K = 10 linear temperatures, choosing q so that the q-path incremental weights of the first step (beta 0 to 1/9) have ESS = N/2 (arm `fsess`) gives an error within 25 percent of the grid-selected q (arm `grid`, code delta 2.6842105263157894, q = 0.997931), or lower. Mechanism: the geometric first step leaves 1.0 to 3.7 effective particles out of 10^4 in the Sonar runs inspected, and the rule removes that collapse by construction. If the error still does not follow, first-step degeneracy is not what sets the error.

## Data

- Pima Indians Diabetes, 768 rows; predictors scaled and an intercept added by the vendored loader, 9 coefficients. Ground truth log p(D) = -391.4943977001596 (the constant in smc/main.py, used for Table 1).
- Sonar, 208 rows, 61 coefficients, ground truth -123.66725198734291 (secondary only).
- Both files are bundled with the vendored particles at commit 6cdf838 (hashes in FEASIBILITY.md). Prior N(0, 5^2 I), logistic likelihood, as in the paper's Eq. 111 and 112.

## Evaluation cohort

- Rule fixed now: Pima seeds 1 to 232 (primary) and Sonar seeds 1 to 60 (secondary). Each seed is run at M = 1 and M = 5 for all four arms (`src/eval_plan.json`, 2,336 runs).
- Development slice used before the seal: seeds 9001 to 10000 only (used: 9001 to 9010 and the timing seeds 9998 and 9999), plus the released-seed replay (seeds 0 to 180). None of these are evaluation seeds.
- Size: 232 Pima clusters is the smallest count that meets the precision floor below. It comes from the development slice: cluster-level SD of the mean log error of the grid arm is 0.823; the SD of the paired difference is taken as sqrt(2) x 0.823 = 1.163, with no credit for pairing; n = ceil((1.96 x 1.163 / 0.15)^2) = 232.
- Design change made at the power check, before the seal: Sonar was moved from the primary cohort to secondary. On the development slice its geometric arm beats the grid arm (paired log ratio grid over geo +1.10, 95 percent interval 0.47 to 1.74, 10 clusters), the reverse of the paper's ordering, so the design cannot show the paper's ordering on Sonar. On Pima it can: -3.15, interval -3.63 to -2.68, 10 clusters.

## Methods

- Code: the authors' SMC sampler, q-path weights, Algorithm 1 and data loaders at commit 6cdf838, driven by `src/qpaths_run.py` (checks the pinned commit and the seal), `src/run_plan.py` (one gzip receipt per cell) and `src/analyze.py`. Environment: `environment/uv.lock`.
- SMC: N = 10^4 particles; fixed schedule `np.linspace(0, 1, 10)[1:]`; resampling at every step (SMC ESSrmin = 1); M random-walk Metropolis steps per temperature with the upstream adaptive proposal (2.38 / sqrt(d) times the particle covariance); estimate log Z = final `logLt`; error ERR = |log Z - ground truth|.
- Arms:
  - `fsess`: code delta d in [0, 18] found by Brent's method (xtol 1e-8) so that ESS of `qdiff(llik, 1/9, 0, q(d), q(d))` = 0.5 N, with q(d) = 1 - 10^(-d), from the initial particles. If the geometric step already has ESS >= 0.5 N, the arm uses the geometric path; if q = 0 is still below 0.5 N, it uses q = 0.
  - `grid`: fixed code delta 2.6842105263157894 for Pima and 2.473684210526316 for Sonar, the released grid choices (`visualizations/table_1/grid.pkl`).
  - `alg1`: the authors' `learn_delta(llik, 0, 0.5 N, 1e-12, restarts=100)` as released, keeping only its delta (Appendix G.1 states 100 restarts; the released per-run file used 500).
  - `geo`: geometric path.
- In `fsess` and `alg1`, q is set before the first incremental weight, and the random state is restored after the rule. Every arm therefore sees the same initial particles and the same random stream for a given seed.
- Mechanism check (one): the median first-step ESS fraction per arm on Pima. `fsess` must be 0.50 +/- 0.01, or the run is a construction failure. If `grid` is already within 0.4 to 0.6, the rule has no lever, and a tie is read as "no lever", not as evidence about the mechanism.

## Control

The strongest equally informed control is `alg1`: it uses the same initial particles and nothing else. It is a secondary contrast here because its baseline was not reproduced: the near-geometric released Q-PATH (ESS) cells differ from ours, like the geometric ones. The primary control is `grid`, which is more informed than the treatment (chosen with the ground truth across 20 values) and whose Pima cell reproduced (median 10.76 against the released 10.77). The primary comparison is therefore conservative against the treatment.

## Primary endpoint

D = ln ERR(fsess) - ln ERR(grid) for each Pima seed and M, averaged over M = 1 and M = 5 within each seed. The summary is the mean of D over the 232 seed clusters with a 95 percent t interval. Numerical target: an upper interval bound below ln 1.25 = 0.223, which is a tie or a win.

## Analysis plan

- Independent unit: the (dataset, seed) cluster. One seed fixes the initial particles for every arm and both move settings, so the M = 1 and M = 5 runs are averaged within the cluster before any interval is computed.
- Method: paired mean of D with a t interval (`src/analyze.py`, `paired`, `ci`, `decide`).
- Decision: win if the interval upper bound < 0 and the mean <= -ln 1.25; loss if the lower bound > 0 and the mean >= ln 1.25; tie if the interval lies inside (-ln 1.25, ln 1.25); otherwise inconclusive.
- Equivalence margin for a tie: ln 1.25 on the error ratio.
- Precision floor: an interval half-width of at most 0.15 at the planned n. Minimum detectable effect at n = 232 with SD 1.163, two-sided 5 percent and 80 percent power: (1.96 + 0.84) x 1.163 / sqrt(232) = 0.214, an error ratio of 1.24.
- Discordant-pair floor: at least 10 clusters with |D| >= ln 1.25. With fewer, the arms are nearly the same run, and a tie is reported as "arms nearly identical".
- Seeds: as in Evaluation cohort. No seed is added or dropped after the seal, except by an amendment.
- Inconclusive: the interval crosses a margin; more than 2 percent of the primary-arm runs fail or give a non-finite log Z; or the mechanism construction check fails.

## Secondary measures

- Per-cell median ERR, Table 1 format, for every arm, dataset and M.
- Contrasts, per dataset, with the same paired method: fsess vs alg1, fsess vs geo, grid vs geo, alg1 vs geo, and fsess vs grid on Sonar.
- Mechanism: the median first-step ESS fraction and the median minimum ESS fraction over the 9 steps per arm; the distribution of the chosen code delta for fsess and alg1.
- CPU seconds per run, and failure counts.

## Costs

2,336 runs, estimated at about 12 minutes for Pima and under 2 minutes for Sonar at 12 workers. This is an estimate from the measured per-run CPU time of the 163 baseline and development runs (0.78 to 7.42 s; alg1 adds an estimated 1.6 s at 100 restarts, scaled from the 500-restart runs). A clean rerun costs the same. Heavy runs go through `python3 -m prt heavy`.

## Rerun tolerance

Same seeds, same environment: every per-run log Z identical to within 1e-9 and the primary mean identical to within 1e-9. The determinism test in `tests/` checks this for one seed. If the rerun is not bit-identical, the tolerance is a primary mean within 0.02 and the same decision; otherwise it is reported as a non-match.

## Failure handling

- Baseline block (before any evaluation run): investigate why our geometric and near-geometric runs differ from the released ones.
  1. Read `seed_all` in the unlicensed helper repository, only inside `private/`, without copying it. Reimplement its seeding and retry the per-run replay of the three released Sonar runs.
  2. If the runs still differ, rerun the replay in a 2021-era environment (pinned wheels only; for example Python 3.8 with NumPy 1.19 and SciPy 1.5) to test the library-version explanation.
  3. Record the findings in `AMENDMENT-1.md`. The evaluation may start only if the Pima grid cell still reproduces and the Pima ordering holds; AMENDMENT-1 states any change to the claims, for example that the geometric and alg1 contrasts are excluded.
- A run that raises or returns a non-finite log Z is kept with its error. Its cluster is dropped from that contrast for both arms and listed in the analysis.
- A timed-out cell keeps its receipt. Corrections are `AMENDMENT-<n>.md` plus a new run directory; results are never overwritten.

## Validation scope

A separate validator, not importing `qpaths_run` or `analyze`, recomputes ERR from the raw `log_z` and the ground-truth constants. It then recomputes the cluster means of D, the interval and the decision, checks the run counts per cell against `src/eval_plan.json`, and checks that the fsess first-step ESS fractions are within 0.50 +/- 0.01. It does not re-derive the SMC estimates themselves.

## Unrun

- The whole evaluation (2,336 runs) and its clean rerun.
- The baseline investigation (seeding, older library stack) and `AMENDMENT-1.md`.
- LIN-3 and every adaptive-schedule row; the paper's 20-point grid (only the released choices are used); recomputing the ground truth; the Pima ground-truth disagreement (-391.494 vs -398.949) is recorded, not resolved.
