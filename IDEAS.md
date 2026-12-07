# Ideas

## Candidates

1. First-step ESS rule for q (chosen). On the fixed linear schedule, choose q by a one-dimensional root find so that the q-path incremental weights of the first actual step (beta 0 to 1/9) have ESS = N/2. The rule uses only the initial prior particles, the same information as the paper's Algorithm 1, and needs neither the ground truth nor a grid. Mechanism: the geometric first step collapses the cloud (first-step ESS of 1.0 to 3.7 particles out of 10^4 in the 6 Sonar runs inspected, 3 released and 3 ours), and a q-path with smaller q spreads that degeneracy. Algorithm 1 as released solves for a different jump than the one the schedule takes (GAP.md, Weakness).
2. ESS-consistent adaptive schedule. In `AdaptiveTempering.logG` the next temperature is found from geometric-path weights (`qdiff` at its default q = 1), while the weights applied are q-path weights. Solve for the temperature from the q-path weights instead and compare ADA errors. This changes the number of temperatures, so compute is confounded with the rule; the cost has to be reported or matched.
3. First-weight consistency in `q_init` modes. Use the newly learned q for the first incremental weight, not the old one, and measure the change in the Q-PATH (ESS) columns. This is a correctness fix with a likely small effect, since it touches one step.
4. Ground-truth audit. Recompute Pima's log p(D) with a long adaptive run, since the released artifacts give two values (-391.494 and -398.949), and rescore Table 1 with both. This is a validation, not a method.

## Novelty check

Not searched (quick depth). No citing papers or later work were searched. The closest paper met in the reading is the q-paths paper itself: its Section 7.1 heuristic (Eq. 39, Algorithm 1) also targets ESS = N/2 with the initial samples, but over a joint (beta_1, q) search that the fixed schedule then overrides. The paper names "an improved heuristic" for q as future work (page 7). The SMC setup follows Chopin and Papaspiliopoulos (2020), Chapter 17, cited by the paper. Whether a fixed-step ESS rule for q already appears in later work is unknown.

## Chosen hypothesis

Candidate 1. On Pima with the fixed linear schedule (K = 10, M = 1 and M = 5, 10^4 particles), choosing q so the first step's q-path weights have ESS = N/2 gives a log marginal likelihood error within 25 percent of the error of the paper's grid-selected q (code delta 2.6842105263157894, q = 0.997931, chosen with the ground truth), or lower.

Mechanism link: the rule acts only on first-step degeneracy. Mechanism check: the median first-step ESS fraction is 0.5 for the rule arm (construction check) and is measured for the grid arm. If the grid arm's first-step ESS fraction is already within 0.4 to 0.6, the rule has no lever and a tie is the expected outcome. If it is far from 0.5 and the errors still tie, first-step ESS is not what sets the error.

Outcomes that can be told apart, on the paired log error ratio (rule over grid) with a 95 percent interval and margin ln 1.25:
- win: the interval lies below 0 and the estimate is at most -ln 1.25;
- tie: the interval lies inside (-ln 1.25, ln 1.25);
- loss: the interval lies above 0 and the estimate is at least ln 1.25;
- anything else is inconclusive.

Secondary contrasts against the paper's Algorithm 1 (as released, 100 restarts) and the geometric path separate "beats the existing heuristic" from "matches the oracle".
