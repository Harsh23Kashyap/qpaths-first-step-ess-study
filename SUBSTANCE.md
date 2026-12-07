# Substance

## What an expert learns

Choosing q before the run so that the first q-path step keeps half of the 10^4 particles effective removes the first-step collapse on Pima, yet leaves 52 percent more log marginal likelihood error than the ground-truth-tuned grid q (232 seed clusters, log ratio 0.420, 95 percent interval 0.349 to 0.490), and the collapse moves to a later step, so by the sealed protocol's reading first-step degeneracy is not what sets the error on a fixed 10-temperature linear schedule.

## Strongest objection

The loss was measured in a library stack where near-geometric runs did not reproduce the released ones: on 3 released Sonar runs, a 2021-era stack lands within 0.12 to 1.01 of the released log Z, against 235 to 381 for the current stack. The q-path grid cells did reproduce (Pima median error 10.76 against the released 10.77), and the rule runs at a nearby q (median code delta 2.43 against 2.68 for the grid on Pima). But no run of the rule was made in the 2021-era stack, so the 52 percent excess error is not shown to hold in the authors' environment.

## Auditor verdict

Accept, not parked as thin. Audited on 2026-12-02 at quick depth: 15 of 15 claims traced to their evidence (76 of 76 display values), separation scan PASS, public-release privacy scan PASS after one fix to a quoted git address. The study is a sealed question with a loss on 232 Pima seed clusters, the grid control beside it, a recorded first validation failure, a second validation that passed 17 of 17 checks and a clean rerun that matched 2,336 of 2,336 runs. The objection above stands: the geometric and Algorithm 1 contrasts hold only in this library environment, and the rule was not run in the 2021-era stack.
