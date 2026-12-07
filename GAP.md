# Gap

Paper: q-Paths: Generalizing the Geometric Annealing Path using Power Means (Masrani, Brekelmans, Bui, Nielsen, Galstyan, Ver Steeg, Wood; UAI 2021; arXiv 2107.00745v1). Code: https://github.com/vmasrani/qpaths_uai_2021 at commit 6cdf838.

## Demonstrated

- Section 7.1 and Table 1: SMC tempering from the prior N(0, 5^2 I) to the posterior of a Bayesian logistic regression, on Pima (768 rows, 9 coefficients with the intercept) and Sonar (208 rows, 61 coefficients), 10^4 particles, 10 seeds per cell, error |log p^(D) - log p(D)| against fixed ground-truth constants. With the fixed linear schedule (K = 10), the best of 20 grid values of q gives a median error 2.45 to 10.2 times lower than the geometric path in all 6 linear-schedule rows (Pima LIN-1: 10.77 vs 79.02; Sonar LIN-1: 93.33 vs 228.7). With the adaptive schedule the gap is smaller (Pima ADA-1: 1.62 vs 2.51) and reverses in one row (Pima ADA-5: 0.52 vs 0.48).
- The paper's ESS heuristic for q (Algorithm 1) is close to the geometric path in every linear row (Pima LIN-1: 80.64 vs 79.02). The released per-run file for Sonar LIN Q-PATH (ESS) shows why: the learned code delta is 3.6 to 4.3 in 29 of 30 runs and 15.99 in one, so q is 0.99975 to 0.99996, or 1.
- Figure 4 (Pima, linear schedule, released file `visualizations/fig_4/pima_unadaptive.pickle`): q in [0.9954, 0.9983] beats the geometric path at every move count shown.
- Assumptions: the ground truth is a constant from 50k-particle runs; the grid choice of q is made with that ground truth, per row.

## Reproducible here

- Every run is CPU-only. Measured CPU time per run at 10^4 particles over the 163 baseline and development runs is 0.78 to 7.42 seconds, and 9.13 to 9.19 seconds with Algorithm 1 at 500 restarts (`cpu_seconds` in `results/baseline/replay-1/` and `results/dev/power-1/`). The authors' sampler, q-path weights, Algorithm 1 and data loaders run unchanged under Python 3.12.13 and NumPy 2.5.5 with one alias restored at run time.
- The authors' released Table 1 outputs (`visualizations/table_1/*.pkl`) reproduce every printed Table 1 entry, including the value in parentheses (a column named `mad`).
- Released-output replay (BASELINE_FIDELITY.md): the q-path cells at the released grid values match (Pima LIN-1 median 10.76 vs 10.77; Sonar 82.27 vs 93.33). The geometric cells do not (Pima 161.09 vs 79.02; Sonar 45.58 vs 228.70), and the Sonar ordering is reversed. Per-run replay failed because our seeding does not give the authors' initial particles. So only the q-path arms and the Pima ordering are reproduced here.

## Weakness

- The grid column picks q per row using the ground truth it is scored against: it is an oracle, not a method. The paper's pre-run heuristic does not recover it in any linear row (heuristic 41.96 to 222.07 against grid 5.79 to 93.33).
- Code reading, not run: in `q_init_fixed_beta` mode, `learn_delta` searches beta and delta together so that a jump from the current beta to a free beta_1 has ESS = N/2, then the fixed schedule discards that beta_1 and steps to 1/9. Its restart loop also rebinds `beta`, which the objective and the bounds use, so restarts after the first optimise a different objective. And the first incremental weight is computed with the old q (q = 1) while the move after it targets the new q.
- Released artifacts disagree on Pima's ground truth: smc/main.py uses -391.4943977001596 for Table 1, while the Figure 4 notebook draws its ground-truth line at -398.94903629580483.
- Here, geometric linear-schedule runs collapse to a few distinct particles after the first step, and the error then does not depend on the number of moves (bit-identical log Z at M = 1 and M = 5 in 3 of 10 Pima and 6 of 10 Sonar development seeds). The authors' released geometric errors do change with M. The cause is not yet known.

## Prior work

- The paper itself (Section 7.1, page 7) names a better q heuristic as future work and calls Algorithm 1 "a rough heuristic" that uses only the initial samples.
- The geometric path and adaptive ESS schedules for SMC samplers follow Chopin and Papaspiliopoulos (2020), Chapter 17, which the paper cites for this setup. Choosing the next temperature by an ESS target is standard there. Choosing q by an ESS target at a fixed first step is not in the paper or its code. No search of later work was run at quick depth (IDEAS.md, Novelty check).

## Outcomes

- Useful: a q chosen before the run from the initial particles alone gives an error within 25 percent of the grid oracle's error, or better, on Pima (a tie or a win against the oracle).
- Tie with the paper's heuristic or the geometric path: the rule is no better than what already exists. That is still informative, as it bounds what first-step information can do.
- Failure: the rule is more than 25 percent worse than the grid oracle, with a confidence interval that excludes a tie.
- Inconclusive: the interval spans both the tie margin and a difference. This includes the case where the baseline discrepancy is not resolved and the evaluation cannot run.
