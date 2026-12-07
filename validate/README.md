# validate

Validators written apart from the run code. They do not import `src/qpaths_run.py` or `src/analyze.py`.

- `validate_eval.py`: recomputes ERR, the cluster means, the interval and the decision from the raw run records and the ground-truth constants in PROTOCOL.md, checks run counts and seed sets against the plan, and plants 7 corruptions that it must reject. Its first record, `results/extension-validation.json`, failed its exposure check and is kept unedited.
- `validate_amendment2.py`: the same checks plus 3 exposure checks against the table in AMENDMENT-2.md, with 11 planted corruptions. Its record is `results/amendment-2-validation.json` (17 of 17 checks, 11 of 11 rejected).
- `compare_rerun.py`: applies PROTOCOL.md, Rerun tolerance, to a clean rerun and writes `results/rerun.json`.

Run from the package folder with the package environment, writing to a new file (each validator refuses to overwrite):

```
environment/.venv/bin/python -B validate/validate_amendment2.py results/eval/run-1 src/eval_plan.json AMENDMENT-2.md <new output json>
```
