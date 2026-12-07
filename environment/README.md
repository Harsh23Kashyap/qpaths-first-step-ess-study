# Environment setup on a fresh machine

Needs uv (0.11 or later) and git. CPU only.

1. From the package root, fetch the authors' code at the pinned commit (Apache-2.0):

   ```
   git clone https://github.com/vmasrani/qpaths_uai_2021 private/code/qpaths
   git -C private/code/qpaths checkout 6cdf83828845f13b20d8d8ae91035b01520d284a
   ```

2. Create the locked environment (Python 3.12; uv downloads it if missing):

   ```
   cd environment
   UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen --python 3.12
   cd ..
   ```

3. Check it:

   ```
   environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests/
   ```

4. Runs go through the plan driver, for example the released-output replay:

   ```
   environment/.venv/bin/python src/run_plan.py results/plans/replay-1.json
   ```

   The driver refuses an output directory that already exists. Evaluation runs (`src/eval_plan.json`) also need an intact seal (`results/freeze.json`) and `AMENDMENT-1.md`; see PROTOCOL.md.

The toolkit module `prt` (seal checks, write-once files, receipts) is imported from `../../toolkit` relative to the package root.
