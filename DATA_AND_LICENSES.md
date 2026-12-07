# Data and licenses

## Datasets

| Dataset | Rows | Source | License | How it is used |
|---|---|---|---|---|
| Pima Indians Diabetes | 768 | bundled with the particles library as `pima-indians-diabetes.data` | original license not verified | primary cohort (232 seed clusters) |
| Connectionist Bench (Sonar, Mines vs. Rocks) | 208 | UCI Machine Learning Repository, https://archive.ics.uci.edu/dataset/151/connectionist+bench+sonar+mines+vs+rocks; the copy bundled with particles was used | CC BY 4.0 (stated on the UCI page) | secondary cohort (60 seed clusters) |

Neither dataset is copied into this repository. Both are read from the authors' repository after it is cloned at the pinned commit.

## Paper and released outputs

- Paper: arXiv 2107.00745v1, CC BY 4.0 (stated on the arXiv abstract page). Numbers quoted from Table 1 are attributed where they appear.
- Released outputs read for the replay: `visualizations/table_1/*.pkl` and the Table 1 and Figure 4 notebooks in https://github.com/vmasrani/qpaths_uai_2021 at commit 6cdf83828845f13b20d8d8ae91035b01520d284a, Apache License 2.0. They were loaded only through an allowlist unpickler and are not copied here.

## Code

| Component | Version | License | In this repository |
|---|---|---|---|
| Code written for this study | | MIT (`LICENSE`) | yes |
| q-paths code (vmasrani/qpaths_uai_2021) | commit 6cdf838 | Apache-2.0 | no, cloned at setup |
| particles (vendored in the q-paths code) | modified copy | MIT, Copyright (c) 2018-2020 Nicolas Chopin | no, comes with the clone |
| NumPy | 2.5.5 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 (wheel metadata) | no, installed by uv |
| SciPy | 1.18.1 | BSD License (wheel metadata) | no, installed by uv |
| pandas | 3.1.2 | BSD-3-Clause | no, installed by uv |
| Numba | 0.68.1 | BSD License (wheel metadata) | no, installed by uv |
| llvmlite | 0.50.0 | BSD-2-Clause AND Apache-2.0 WITH LLVM-exception | no, installed by uv |
| tqdm | 4.70.1 | MPL-2.0 AND MIT | no, installed by uv |
| pytest | 9.2.0 | MIT | no, installed by uv |
| Vite | 7.3.8 | MIT | no, installed by npm |
| TypeScript | 5.9.3 | Apache-2.0 | no, installed by npm |

Exact Python pins are in `environment/uv.lock` and the Node pins in `website/package-lock.json`.

## Not used publicly

A helper repository the authors' code imports has no license. It was read only in a private folder; nothing from it is copied here, and `src/qpaths_shims/ml_helpers.py` is our own rewrite of the one helper the run needs.
