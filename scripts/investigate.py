"""Baseline investigation driver: run seedcheck_replay.py in the current stack and in the 2021-era stack, one receipt each.

Writes results/baseline/investigation-1/ (refuses to reuse it) and a summary against the released per-run values that the
first replay read from the authors' df.pkl (results/baseline/replay-1/summary.json).
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

OUT = os.path.join(PKG, "results", "baseline", "investigation-1")
SCRIPT = os.path.join(PKG, "scripts", "seedcheck_replay.py")
STACKS = {
    "current": os.path.join(PKG, "environment", ".venv", "bin", "python"),
    "stack-2021": os.path.join(PKG, "private", "env-2021", "bin", "python"),
}


def main():
    os.makedirs(os.path.join(OUT, "receipts"))
    with open(os.path.join(PKG, "results", "baseline", "replay-1", "summary.json")) as f:
        released = {r["seed"]: r for r in json.load(f)["per_run"]}
    summary = {"released_source": "results/baseline/replay-1/summary.json (values read from df.pkl)", "stacks": {}}
    for name, python in STACKS.items():
        out = os.path.join(OUT, f"{name}.jsonl")
        rec = integrity.run_with_receipt([python, "-W", "ignore", SCRIPT, "--out", out],
                                         os.path.join(OUT, "receipts", f"{name}.json.gz"), cwd=PKG, timeout=1800,
                                         inputs=(SCRIPT,))
        rows = []
        if os.path.exists(out):
            with open(out) as f:
                rows = [json.loads(line) for line in f]
        per_run = []
        for r in rows:
            ref = released.get(r["seed"], {})
            per_run.append({
                "seed": r["seed"], "error": r.get("error"),
                "delta": r.get("delta"), "delta_released": ref.get("delta_released"),
                "log_z": r.get("log_z"), "log_z_released": ref.get("log_z_released"),
                "abs_diff_delta": abs(r["delta"] - ref["delta_released"]) if "delta" in r and ref else None,
                "abs_diff_log_z": abs(r["log_z"] - ref["log_z_released"]) if "log_z" in r and ref else None,
                "ess_first": r.get("ess_first"),
            })
        matched = [p for p in per_run if p["abs_diff_delta"] is not None and p["abs_diff_delta"] <= 1e-5
                   and p["abs_diff_log_z"] <= 1e-4]
        summary["stacks"][name] = {
            "returncode": rec["returncode"], "seconds": rec["seconds"],
            "versions": {k: rows[0].get(k) for k in ("python", "machine", "numpy", "scipy")} if rows else None,
            "per_run": per_run, "matched_within_tolerance": len(matched), "of": len(per_run),
        }
        print(name, "rc", rec["returncode"], "matched", len(matched), "of", len(per_run), flush=True)
    with integrity.open_new(os.path.join(OUT, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
