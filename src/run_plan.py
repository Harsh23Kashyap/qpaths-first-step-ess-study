"""Run every cell of a plan file through qpaths_run.py, one gzip receipt per cell.

Plan format: {"phase": "replay|dev|eval", "out_dir": "results/...", "extra": [...], "cells": [
  {"dataset": "pima", "moves": 1, "arm": "geo", "seeds": "9001-9010"}, ...]}
The cell runner checks the phase rules and the seal; this driver refuses to reuse an output directory.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

RUNNER = os.path.join(PKG, "src", "qpaths_run.py")


def main(plan_path):
    with open(plan_path) as f:
        plan = json.load(f)
    out_dir = os.path.join(PKG, plan["out_dir"])
    if os.path.exists(out_dir):
        raise SystemExit(f"{plan['out_dir']} exists; results are never overwritten, use a new directory")
    os.makedirs(os.path.join(out_dir, "receipts"))
    failures = 0
    for cell in plan["cells"]:
        name = f"{cell['dataset']}-M{cell['moves']}-{cell['arm'].replace(':', '_')}"
        cmd = [sys.executable, "-W", "ignore", RUNNER, "--phase", plan["phase"], "--dataset", cell["dataset"],
               "--moves", str(cell["moves"]), "--arm", cell["arm"], "--seeds", cell["seeds"], "--out-dir", out_dir]
        cmd += plan.get("extra", [])
        rec = integrity.run_with_receipt(cmd, os.path.join(out_dir, "receipts", f"{name}.json.gz"), cwd=PKG,
                                         timeout=plan.get("timeout", 1800), inputs=(RUNNER, plan_path))
        status = "ok" if rec["returncode"] == 0 else f"FAILED rc={rec['returncode']} timed_out={rec['timed_out']}"
        failures += rec["returncode"] != 0
        print(f"{name}: {status} in {rec['seconds']} s", flush=True)
        if rec["returncode"] != 0:
            print(rec["stderr"][-2000:], flush=True)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
