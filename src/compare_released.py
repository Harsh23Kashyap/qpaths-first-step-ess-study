"""Compare a replay directory with the authors' released Table 1 outputs; writes <replay_dir>/summary.json once."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import released_outputs  # noqa: E402

PKG = released_outputs.PKG
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

CELLS = {  # replay file -> (released pickle, dataset, adaptive, M)
    "pima-M1-released_fixed_20.jsonl": ("table_1/geo.pkl", "pima", "fixed", 1),
    "pima-M1-released_fixed_2.6842105263157894.jsonl": ("table_1/grid.pkl", "pima", "fixed", 1),
    "sonar-M1-released_fixed_20.jsonl": ("table_1/geo.pkl", "sonar", "fixed", 1),
    "sonar-M1-released_fixed_2.473684210526316.jsonl": ("table_1/grid.pkl", "sonar", "fixed", 1),
}
PER_RUN = "sonar-M1-released_q_init_fixed_beta_20.jsonl"


def read(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def main(replay_dir):
    summary = {"per_run": [], "cells": []}
    released = released_outputs.load("table_1/df.pkl")
    for rec in sorted(read(os.path.join(replay_dir, PER_RUN)), key=lambda r: r["seed"]):
        row = released[(released.M == 1) & (released.seed == rec["seed"])].iloc[0]
        summary["per_run"].append({
            "seed": rec["seed"], "delta_ours": rec["code_delta"], "delta_released": float(row.delta),
            "log_z_ours": rec["log_z"], "log_z_released": float(row.last_loglik),
            "abs_diff_delta": abs(rec["code_delta"] - float(row.delta)),
            "abs_diff_log_z": abs(rec["log_z"] - float(row.last_loglik))})
    for name, (pkl, dataset, adaptive, moves) in CELLS.items():
        recs = read(os.path.join(replay_dir, name))
        table = released_outputs.load(pkl).reset_index()
        row = table[(table.dataset_name == dataset) & (table.adaptive == adaptive) & (table.M == moves)].iloc[0]
        errs = np.array([r["err"] for r in recs])
        summary["cells"].append({
            "file": name, "n_runs": len(recs), "median_ours": float(np.median(errs)),
            "median_released": float(row["median"]), "abs_diff_median": abs(float(np.median(errs)) - float(row["median"])),
            "mean_abs_dev_ours": float(np.mean(np.abs(errs - errs.mean()))),
            "median_abs_dev_ours": float(np.median(np.abs(errs - np.median(errs)))),
            "mad_released": float(row["mad"])})
    with integrity.open_new(os.path.join(replay_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
