# Feasibility

Checked 2026-12-02 on the CPU-only Apple laptop (14 cores), no GPU.

## Tools

- uv 0.11.31 (Homebrew), managed CPython 3.12.13 (`uv python list --only-installed` showed it already present).
- Lockfile: `environment/uv.lock` (sha256 4e1b1da67e4ef748e331cc21c5d7bf4b1684d3d38d26e11c9626db6b529912bb), from `environment/pyproject.toml` (sha256 c11491816f7b4ad664d0bf31d5cab3810379510fb9eed3a61f39f5a22ca20a1b). Resolved: numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, numba 0.68.1 (llvmlite 0.50.0), tqdm 4.70.1, pytest 9.2.0. All wheels, no compile step.
- numba is needed only because the vendored particles imports `hilbert.py` at import time; no numba code runs on this path.

## Install commands used

```
cd environment
uv lock --python 3.12
UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen --python 3.12
```

## Pinned inputs

- Code: https://github.com/vmasrani/qpaths_uai_2021 at 6cdf83828845f13b20d8d8ae91035b01520d284a (Apache-2.0, LICENSE sha256 a5de6c692ad2fde49660d1b7a87d200ca7ada9e93e3f019e251c26c831912e83), cloned to `private/code/qpaths`. The runner refuses to start if HEAD differs or tracked files are modified.
- `smc/src/qhelpers.py` sha256 b13a9af29658b82a1deb4f376d60c9901973a261947b847c029096f80e34a70c; `smc/src/particles/smc_samplers.py` sha256 9090614a5191518d65c3c52b9d68e89b3aa85c3151351c23b7590b2d29937770.
- Data (bundled with the vendored particles, MIT): `pima-indians-diabetes.data` sha256 06f5b7c2cd7bca686fda4f92eab5f61e7ff6426a9acefa2e3dda04fc54293cf5; `sonar.all-data` sha256 e90434cdbf00fcf93ffa911fe447ae25606979658e60f1d32e155c3b5240234d.
- Paper PDF: arXiv 2107.00745v1, sha256 bb1ef6817556ae34f9729a2f48560fbad0049aa2031ba00498621fbc1acdb9a4 (shared cache).
- Released outputs read: `visualizations/table_1/{df,geo,grid,q_heuristic}.pkl`, loaded only through an allowlist unpickler (`src/released_outputs.py`) after listing their pickle globals with `pickletools`; only pandas, numpy, `builtins.slice` and the vendored `src.particles.collectors` classes are allowed.

## Preflight

- Compatibility: upstream `as_2d_array` calls `theta.view(np.float)`, removed in NumPy 1.24; the runner sets `np.float = float` (the old alias) before import and edits no upstream file. NumPy 2.5 warns that setting `.shape` (upstream line 197) is deprecated; it still works.
- `machine_learning_helpers` has no license: `BestMeter` was rewritten from its call sites; `seed_all` was not read, and seeding is done with `np.random.seed` and `random.seed`. The released-output replay shows this does not reproduce the authors' random stream (BASELINE_FIDELITY.md).
- Smoke and timing probe (seeds 9998 and 9999; see `results/exposure-ledger.md`): all runs finite. Measured CPU per run at 10^4 particles: 0.78 to 7.42 s for SMC runs, 9.13 to 9.19 s with Algorithm 1 at 500 restarts (163 recorded runs).
- Tests: `environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests/` gave 8 passed.
- Estimated evaluation cost (PROTOCOL.md cohort): 2,336 runs. That is about 12 minutes for Pima and under 2 minutes for Sonar at 12 workers, from the measured per-run times; this is an estimate, not a measurement.
