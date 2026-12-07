# src

Run code for the q-path SMC experiment. It wraps the authors' code at commit 6cdf838, which is fetched into `private/code/qpaths` (see `environment/README.md`) and is not copied here.

- `qpaths_run.py`: runs one cell (dataset, arm, M, seeds) on the fixed linear schedule; checks the pinned commit, the seal in `results/freeze.json` and the amendment block before any evaluation cell, and writes its output once.
- `run_plan.py`: runs every cell of a plan file and writes one gzip receipt per cell. Usage: `environment/.venv/bin/python src/run_plan.py <plan.json>`. It refuses an output folder that exists.
- `analyze.py`: primary endpoint, contrasts and decision rule from PROTOCOL.md. Usage: `environment/.venv/bin/python src/analyze.py <run dir>`.
- `released_outputs.py`: loads the authors' released Table 1 and Figure 4 pickles through an allowlist unpickler.
- `compare_released.py`: compares a replay folder with the released outputs and writes `summary.json` once.
- `qpaths_shims/ml_helpers.py`: our stand-in for the one helper the upstream code imports from an unlicensed repository, rewritten from its call sites.
- `eval_plan.json`: the sealed evaluation plan (2,336 runs in 16 cells). Never edit it; copy it with a new `out_dir` for a rerun.

These files import the integrity helper `prt` from `../../toolkit`.
