# scripts

The baseline investigation from PROTOCOL.md, Failure handling, recorded in AMENDMENT-1.md.

- `seedcheck_replay.py`: replays the 3 released Sonar Q-PATH (ESS) runs and compares each log Z with the released value.
- `investigate.py`: runs `seedcheck_replay.py` in the current stack and in the 2021-era stack, one receipt each, into `results/baseline/investigation-1/`, and refuses to run if that folder exists.

The 2021-era stack (Python 3.8.20 under Rosetta, NumPy 1.19.5, SciPy 1.5.4, Numba 0.53.1) was built from pinned wheels; its setup log is private. Both scripts import `prt` from `../../toolkit`.
