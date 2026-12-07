# Baseline fidelity

Written on 2026-12-02 before any baseline run. Reported, Ours and Tolerance below were fixed first; Verdict is appended after the runs.

## Reported

- Paper: Table 1 (page 6 of arXiv 2107.00745v1), linear-schedule rows. Median absolute error |log p^(D) - log p(D)| over 10 seeds, 10^4 particles, K = 10, against the ground-truth constants in smc/main.py (Pima -391.4943977001596, Sonar -123.66725198734291). LIN-1 values: Pima GEO 79.02, GRID 10.77; Sonar GEO 228.7, GRID 93.33. Reported ordering in all six LIN rows: GRID error below GEO error.
- Released outputs (the authors' repository at commit 6cdf838, `visualizations/table_1/`): `geo.pkl`, `grid.pkl` and `q_heuristic.pkl` hold one row per Table 1 cell with columns `median` and `mad`; their values match every printed Table 1 entry, so the value in parentheses is the column the authors named `mad`. `grid.pkl` gives the chosen grid value per row: code delta 2.684211 (q = 0.997931) for Pima LIN and 2.473684 (q = 0.996640) for Sonar LIN, both points of `np.linspace(1, 5, 20)`. `df.pkl` holds the 30 per-run records of one cell, Sonar, linear schedule, Q-PATH (ESS) (`adaptive = q_init_fixed_beta`, 500 restarts), with per-run seed, learned delta and final log-likelihood estimate. Seeds follow the code's rule seed = int(M x i x delta x 1) for run i.
- Released per-run values used here (Sonar, M = 1, `q_init_fixed_beta`): seed 0, delta 4.053348, log Z -288.770902; seed 20, delta 3.729533, log Z -431.738346; seed 40, delta 4.345138, log Z -349.548066.

## Ours

- Code path: the authors' SMC sampler, q-path weights, Algorithm 1 (`learn_delta`) and data loaders at commit 6cdf838, run from `private/code/qpaths/smc` through `src/qpaths_run.py`. The driver `ssm_sampler_experiments.py` is replaced by `run_one`, which repeats its steps (copy data, seed, shuffle rows, logistic-regression likelihood, prior N(0, 5^2 I), `AdaptiveTempering`, `particles.SMC` with ESSrmin = 1).
- Differences from the authors' setting: Python 3.12.13 and NumPy 2.5.5 instead of the 2021 stack (the removed alias `np.float` is restored to the builtin `float` at run time); `BestMeter` reimplemented from its call sites; seeding assumed to be `np.random.seed(seed)` plus `random.seed(seed)`, because the authors' `seed_all` is in an unlicensed repository that was not read; no sacred, wandb or parallel helpers; ground truth taken from the constants, not recomputed.
- Slice (no retraining; nothing here is trained): (a) per-run replay of the three released Sonar Q-PATH (ESS) LIN-1 runs above, 500 restarts as released; (b) cell replay of four Table 1 cells at the released seeds: Pima LIN-1 GEO (seeds 0, 20, ..., 180), Pima LIN-1 GRID at delta 2.6842105263157894 (seeds 0, 2, 5, 8, 10, 13, 16, 18, 21, 24), Sonar LIN-1 GEO (seeds 0, 20, ..., 180), Sonar LIN-1 GRID at delta 2.473684210526316 (seeds 0, 2, 4, 7, 9, 12, 14, 17, 19, 22). 43 runs in total.
- Separately, a development slice for the power check (seeds 9001 to 9010, never used for evaluation): Pima and Sonar, M = 1 and M = 5, arms GEO and the two grid values above.

## Tolerance

Stated before running.

- Exact replay: for each of the 3 released runs, |delta ours - delta released| <= 1e-5 and |log Z ours - log Z released| <= 1e-4 (the released values are printed to 6 decimals). All 3 within: "released-output replay matched".
- Cell replay: for each of the 4 cells, our median error within 1e-3 of the released median (79.024614, 10.774173, 228.696156, 93.333829) counts as an exact cell match. If runs do not match exactly (different random stream or rounding), the fallback tolerance is: our median within a factor of 1.5 of the released median in every cell, and GEO median / GRID median >= 2 in both datasets (released ratios 7.3 for Pima and 2.45 for Sonar).
- Decision: exact matches, or the fallback met in all 4 cells, means the pipeline is accepted for the extension. The fallback met with the exact replay failing means "ordering and scale reproduced, runs not bit-identical", recorded with the cause if found. The ordering failing in either dataset means "not reproduced": the extension does not start and the discrepancy is investigated first.

## Verdict

Filled after the runs (released-output replay, 43 runs, `results/baseline/replay-1/`, summary in `summary.json`, one receipt per cell in `receipts/`).

Verdict: not reproduced. By the rule fixed above, the extension does not start until the discrepancy is investigated (PROTOCOL.md, Failure handling).

- Exact replay failed, 0 of 3 runs matched. Learned delta, ours against released: 3.655 vs 4.053 (seed 0), 3.709 vs 3.730 (seed 20), 3.833 vs 4.345 (seed 40). log Z: -53.35 vs -288.77, -51.10 vs -431.74, -107.11 vs -349.55. The first-step ESS already differs (seed 0: 1.65 vs 3.07 particles per 10^4), so the initial particles differ: our seeding does not reproduce the authors' random stream. The unread `seed_all` helper is the first suspect.
- Cell replay, median error over the 10 released seeds, ours against released:

| Cell | Ours | Released | Ratio |
|---|---|---|---|
| Pima LIN-1 GEO | 161.09 | 79.02 | 2.04 |
| Pima LIN-1 GRID (q = 0.997931) | 10.76 | 10.77 | 1.00 |
| Sonar LIN-1 GEO | 45.58 | 228.70 | 0.20 |
| Sonar LIN-1 GRID (q = 0.996640) | 82.27 | 93.33 | 0.88 |

- Exact cell match (within 1e-3): 0 of 4 cells. Fallback, median within a factor of 1.5: 2 of 4 (both GRID cells). Ordering: Pima holds (GEO / GRID = 15.0, released 7.3). Sonar is reversed (GEO 45.58 below GRID 82.27; released GEO 228.70 above GRID 93.33).
- The development slice (seeds 9001 to 9010, `results/dev/power-1/`) agrees. Pima: GEO median 133.96 against 12.94 for the GRID q (M = 1). Sonar: GEO median 22.93 against 72.83 (M = 1). Our geometric runs collapse after the first step. In 3 of 10 Pima seeds and 6 of 10 Sonar seeds, the GEO log Z is bit-identical at M = 1 and M = 5. The median ESS fraction at steps 2 to 9 is 0.90 to 1.00, so the Metropolis moves are not moving the few distinct particles left. In the released GEO cells the error does change with M (Pima 79.02, 59.11 and 45.63 for M = 1, 3 and 5), so their geometric runs did not collapse this way. Why they differ is not known yet. Candidates: the seeding, and the NumPy and SciPy versions. Neither has been tested.
- What did reproduce: the q-path cells at the released grid values (Pima 10.76 vs 10.77; Sonar within a factor of 1.13), and the Pima ordering.
