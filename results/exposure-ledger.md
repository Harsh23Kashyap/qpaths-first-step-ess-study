# Exposure ledger

What was seen or run before the protocol seal, so later readers can judge what could have shaped the design.

| When (2026-12-02) | What | Seeds | What was looked at |
|---|---|---|---|
| stages 1 to 3 | Paper Table 1 and Figure 4 as printed | none | all printed values |
| stage 4 to 8, preflight | Smoke run, `geo`, Pima, N = 300 | 9999 | finiteness, dimension, run time |
| stage 4 to 8, preflight | Timing probe, N = 10^4, M = 1: `geo` (Pima M = 1 and 5, Sonar M = 1 and 5), `fsess` and `alg1` (Pima and Sonar, M = 1 each) | 9998, 9999 | wall time and finiteness only; log Z and error were not printed. This executed the extension arms once per dataset; it is recorded as a deviation from "do not run the extension", with no outcome seen |
| stage 4 to 8 | Released pickles `visualizations/table_1/*.pkl` | released seeds | per-cell median and mad for all 36 Table 1 cells; 30 per-run records of Sonar LIN Q-PATH (ESS) (seed, delta, log Z) |
| stage 4 to 8 | Figure 4 notebook source | none | the plotted ground-truth line value, -398.94903629580483 |
| stage 4 to 8, baseline | Released-output replay, plan `results/plans/replay-1.json` | 0 to 180 (released seeds) | all outputs |
| stage 4 to 8, development slice | Power check, plan `results/plans/dev-power-1.json` | 9001 to 9010 | all outputs |

Evaluation seeds 1 to 1000 were not run by any arm before the seal.

Correction added after the evaluation (AMENDMENT-2.md): the line above is wrong. The replay row ran 32 runs on 18 Pima and 12 Sonar evaluation-cohort seeds (listed in AMENDMENT-2.md), and 30 of them are bit-identical to grid or geo evaluation runs at M = 1.
