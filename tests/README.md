# tests

Unit tests for the runner and the analysis (`test_qpaths_run.py`, 8 tests): the rule hits its ESS target, keeps the geometric path when the first step is already above it and leaves the random stream unchanged; the same seed gives the same finite result; phase rules; evaluation refuses to run without an intact seal; outputs are never overwritten; the decision rule.

```
environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests/
```

They import `src/qpaths_run.py` and `src/analyze.py`, so they need the authors' code in `private/code/qpaths` and `prt` from `../../toolkit`.
