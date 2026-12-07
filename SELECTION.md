# Paper selection: Frank Wood (UBC)

Date checked: 2026-12-02. Depth: express. Two candidates were assessed in order and the first one that passed the feasibility gate was taken. Candidates came from the OpenAlex works list for author A5017069785 (UBC and Amii affiliation, 68 works since 2019) filtered for small CPU inference experiments (sequential Monte Carlo, importance sampling, probabilistic programming), then from code search in the PLAI group's GitHub organisation.

## Gate used

- Authorship: the professor is an author, checked against the paper or a bibliographic record, with affiliations and co-authors.
- Access: open-access PDF.
- Artifact: released code with a LICENSE file that was read; Python or JavaScript dependencies installable with pip or npm; no compile-from-source toolchain.
- Data: public, with a stated license where one can be found.
- Compute fit: the primary experiment and its clean rerun fit in about 30 minutes on a CPU-only Apple laptop (14 cores), so about 15 minutes each, estimated conservatively; no GPU; no wall-clock timing claims.
- Scale: a reduced scale exists at which the reported effect should still show.

## Candidate 1: q-Paths: Generalizing the Geometric Annealing Path using Power Means

- Venue and year: UAI 2021 (PMLR volume 161, https://proceedings.mlr.press/v161/masrani21a.html). Open access: https://arxiv.org/abs/2107.00745 (v1, 1 Jul 2021, CC BY 4.0).
- Authors, from the first page of the arXiv PDF: Vaden Masrani (UBC, equal contribution), Rob Brekelmans (USC Information Sciences Institute, equal contribution), Thang Bui (University of Sydney), Frank Nielsen (Sony CSL), Aram Galstyan (USC ISI), Greg Ver Steeg (USC ISI), Frank Wood (UBC and MILA, last author). OpenAlex lists some co-author affiliations differently; the PDF is used.
- Code: https://github.com/vmasrani/qpaths_uai_2021, the link given in Section 7 of the paper, commit 6cdf83828845f13b20d8d8ae91035b01520d284a (also the HEAD of the mirror https://github.com/plai-group/qpaths_uai_2021). LICENSE file read: Apache License 2.0. The SMC experiment vendors a modified copy of the particles SMC library (upstream https://github.com/nchopin/particles, LICENSE read: MIT, Nicolas Chopin). It also imports helper functions from https://github.com/vmasrani/machine_learning_helpers, which has no LICENSE file at its default branch (LICENSE and LICENSE.md both return HTTP 404 on 2026-12-02); those helpers (seeding, a parallel map, config dot-access, a best-value meter) are small and will be reimplemented rather than copied.
- Data: the Pima Indians Diabetes data (768 rows) and the UCI Sonar data (208 rows), both shipped in the vendored particles datasets folder. Sonar is CC BY 4.0 on the UCI repository page (read). The original license of the Pima data was not verified; it is redistributed inside the MIT-licensed particles repository.
- Primary experiment: Section 7.1, Table 1 and Figure 4. SMC tempering from the prior to the posterior of a Bayesian logistic regression, comparing the geometric path with q-paths, and reporting the median absolute error of the log marginal likelihood estimate over 10 seeds against a ground-truth value.
- Feasibility gate:
  - Authorship: pass.
  - Access: pass.
  - Artifact: pass. Pure Python with numpy, scipy and pandas from pip; sacred and wandb are logging only and wandb is switched off with the `--unobserved` flag. No compile step, no GPU code on this path.
  - Data: pass for Sonar (CC BY 4.0); Pima is public but its license is unverified, recorded as a caveat.
  - Compute fit: pass, as an estimate that has not been measured. With 10^4 particles, a linear schedule of 10 temperatures and 1, 3 or 5 random-walk Metropolis steps, one run needs about 9 x (M + 1) vectorised likelihood evaluations over a 768 by 10^4 matrix (Pima) or a 208 by 10^4 matrix (Sonar). The linear-schedule block of Table 1 at reduced grid size (2 datasets x 3 move settings x 10 seeds x the geometric path plus 5 values of q = 360 runs) is estimated at a few minutes across 14 cores. If a timing probe at the next stage disagrees, the particle count drops to 10^3.
  - Scale: pass. The reported gap is large at paper scale (Pima, linear schedule, 1 move step: median error 79.02 for the geometric path versus 10.77 for the best q-path grid value), so fewer grid points should still show it.
  - Result: PASS.
- Substance scores: scientific value 20 of 30 (a one-parameter family of annealing paths with a closed-form energy that contains the geometric path); centrality 18 of 25 (SMC and annealed importance sampling are core to his approximate inference work; he is last author with a UBC affiliation, but the paper is not probabilistic-programming specific); headroom 16 of 20 (the code path leaves testable questions open: the adaptive next-temperature search uses geometric-path weights, the ESS heuristic for q is a rough initialisation by the authors' own account, and the ground-truth values are fixed constants); scale invariance 12 of 15; application and fit 8 of 10. Total 74 of 100.

## Candidate 2: Amortized Rejection Sampling in Universal Probabilistic Programming

- Venue and year: AISTATS 2022 (PMLR volume 151, https://proceedings.mlr.press/v151/naderiparizi22a.html). Open access: https://arxiv.org/abs/1910.09056.
- Authors, from the OpenAlex record: Saeid Naderiparizi (UBC), Adam Ścibior, Andreas Munk (UBC), Mehrdad Ghadiri (Georgia Institute of Technology), Atılım Güneş Baydin, Bradley Gram-Hansen, Christian Schröder de Witt, Robert Zinkov, Philip H. S. Torr, Tom Rainforth, Yee Whye Teh (University of Oxford for these seven in OpenAlex) and Frank Wood (last author; no affiliation in OpenAlex). The repository LICENSE names "PLAI Group at UBC". The PDF author block was not read because this candidate was not chosen.
- Code: https://github.com/plai-group/amortized-rejection-sampling, commit 1e85253ae1e6ef1c939e1c488e55f9d95ee48355. LICENSE file read: MIT. The method itself lives in a fork of the pyprob library pulled in as a git submodule over SSH (repository github.com/saeidnp/pyprob, per the .gitmodules file), not a release on PyPI; upstream pyprob is BSD 2-Clause (LICENSE read).
- Data: none external; every experiment simulates its own data (Marsaglia, Beta and mini-SHERPA models).
- Feasibility gate:
  - Authorship: pass on the bibliographic record.
  - Access: pass.
  - Artifact: conditional. The fork installs with pip from git, but only through a submodule URL that needs an SSH key.
  - Data: pass.
  - Compute fit: fail for the primary experiment. The Marsaglia experiment (Figure 2 per the repository README) first trains an LSTM inference network with 512 units on 2 x 10^6 traces (`configs/marsaglia_training.json`), which is not expected to finish in 15 minutes on a CPU. The Beta experiment needs no training but is not the headline result.
  - Scale: unknown. Whether the infinite-variance failure of the naive estimator still shows with a much smaller training budget was not established.
  - Result: FAIL on compute fit.
- Substance scores: scientific value 22 of 30; centrality 22 of 25 (rejection loops in universal probabilistic programs are squarely his area); headroom 12 of 20; scale invariance 6 of 15; application and fit 8 of 10. Total 70 of 100.

## Chosen paper

Chosen paper: q-Paths: Generalizing the Geometric Annealing Path using Power Means (Masrani, Brekelmans, Bui, Nielsen, Galstyan, Ver Steeg and Wood, UAI 2021).

Why it won: it is the first candidate that passed the gate. Its primary experiment is a CPU-only SMC run from an Apache-2.0 code path with pip dependencies and public data, and it is in his approximate inference area. The result to reproduce is the linear-schedule rows of Table 1 for Pima and Sonar, with Figure 4 as a visual check; the adaptive-schedule rows are second priority if time allows.
