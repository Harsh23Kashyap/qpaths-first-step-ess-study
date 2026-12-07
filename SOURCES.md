# Sources

All fetched on 2026-12-02 unless stated otherwise.

## Paper

- q-Paths: Generalizing the Geometric Annealing Path using Power Means. Masrani, Brekelmans, Bui, Nielsen, Galstyan, Ver Steeg, Wood. UAI 2021.
  - arXiv 2107.00745v1, https://arxiv.org/abs/2107.00745, PDF https://arxiv.org/pdf/2107.00745v1, sha256 bb1ef6817556ae34f9729a2f48560fbad0049aa2031ba00498621fbc1acdb9a4, 21 pages. License: CC BY 4.0 (stated on the arXiv abstract page). Used for: method, Section 7.1 SMC experiment, Table 1, Figures 4 and 6, Appendix G. Stored in the shared cache, not in this package.
  - Proceedings page https://proceedings.mlr.press/v161/masrani21a.html. URL taken from the OpenAlex record; page not fetched.

## Code

- https://github.com/vmasrani/qpaths_uai_2021, commit 6cdf83828845f13b20d8d8ae91035b01520d284a (same HEAD as the mirror https://github.com/plai-group/qpaths_uai_2021). License: Apache License 2.0 (LICENSE file read). Used for: the SMC code path behind Table 1 (smc/main.py, smc/src/ssm_sampler_experiments.py, smc/src/qhelpers.py, the tempering classes in smc/src/particles/smc_samplers.py).
- particles, https://github.com/nchopin/particles. License: MIT, Copyright (c) 2018-2020 Nicolas Chopin (LICENSE file read). A modified copy is vendored in the repository above. Used for: the SMC sampler, the resampling and the bundled Pima and Sonar data.
- Released outputs in the same repository and commit: `visualizations/table_1/df.pkl`, `geo.pkl`, `grid.pkl`, `q_heuristic.pkl` and the notebook `visualizations/table_1/plot.ipynb`; `visualizations/fig_4/plot.ipynb` (source only). License: Apache License 2.0 (repository LICENSE). Used for: the released-output replay in BASELINE_FIDELITY.md, the grid choices of q, and the Figure 4 ground-truth line. Pickles were loaded only through an allowlist unpickler.
- PyPI packages pinned in `environment/uv.lock`: numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, numba 0.68.1, llvmlite 0.50.0, tqdm 4.70.1, pytest 9.2.0 and their dependencies, installed as wheels with uv 0.11.31. Used for: running the authors' code and the tests.
- machine_learning_helpers, https://github.com/vmasrani/machine_learning_helpers. No LICENSE file found at the default branch (HTTP 404 for LICENSE and LICENSE.md); README read only. Used for: identifying which helper functions the SMC script imports, so they can be reimplemented. Not copied.

## Data

- Connectionist Bench (Sonar, Mines vs. Rocks), UCI Machine Learning Repository, https://archive.ics.uci.edu/dataset/151/connectionist+bench+sonar+mines+vs+rocks. License: CC BY 4.0 (stated on the page). 208 rows. Used for: one of the two Table 1 datasets. The copy used is the one bundled with particles.
- Pima Indians Diabetes, bundled with particles as `pima-indians-diabetes.data`. 768 rows. Original license not verified. Used for: the other Table 1 dataset.

## Official pages

- https://www.cs.ubc.ca/people/frank-wood (UBC Computer Science people page). Used for: current title, department and research areas.
- https://www.cs.ubc.ca/~fwood/ (personal research page). Used for: research interests and the selected-publications list.

## Candidate discovery and the second candidate

- OpenAlex API, author A5017069785 and the works filtered from 2019-01-01, https://api.openalex.org/works?filter=author.id:A5017069785,from_publication_date:2019-01-01. OpenAlex data is CC0. Used for: the candidate list, venue URLs and the second candidate's author record.
- GitHub organisation search pages for plai-group (keywords rejection, qpath, uncertain, evidence, epidemiolog, smc). Used for: finding the code of both candidates.
- Amortized Rejection Sampling in Universal Probabilistic Programming, AISTATS 2022, https://arxiv.org/abs/1910.09056. PDF not downloaded. Used for: the second candidate's entry.
- https://github.com/plai-group/amortized-rejection-sampling, commit 1e85253ae1e6ef1c939e1c488e55f9d95ee48355. License: MIT (LICENSE file read). README and configs/marsaglia_training.json read for the compute check.
- pyprob, https://github.com/pyprob/pyprob. License: BSD 2-Clause (LICENSE file read). Used for: the second candidate's dependency check.

## Not usable on this date

- The arXiv export API (export.arxiv.org) returned HTTP 403 to scripted queries, so OpenAlex was used instead.
