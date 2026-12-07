"""Compare a clean rerun directory with the original run by PROTOCOL.md, Rerun tolerance.

Exact rule: every per-run log Z and the primary mean within 1e-9. Fallback when not bit-identical: primary mean
within 0.02 and the same decision. cpu_seconds, receipt timings and progress timestamps are not compared.

usage: compare_rerun.py <original_run_dir> <rerun_dir> <plan_json> <out_json> <command run> ...
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_eval import PKG, by_key, contrast, grid_arm, load_run, protocol_constants  # noqa: E402

FIELDS = ("log_z", "err", "code_delta", "q", "ess_fraction", "exponents", "finite")


def primary(recs, plan, gt):
    recs = copy.deepcopy(recs)
    for rs in recs.values():
        for r in rs:
            r["err_recomputed"] = abs(r["log_z"] - gt[r["dataset"]])
    return contrast(by_key(recs), "pima", "fsess", grid_arm(plan, "pima"))


def main(orig_dir, rerun_dir, plan_rel, out_rel, *commands):
    gt = protocol_constants(open(os.path.join(PKG, "PROTOCOL.md")).read())
    plan = json.load(open(os.path.join(PKG, plan_rel)))
    a, b = by_key(load_run(orig_dir, plan)), by_key(load_run(rerun_dir, plan))
    differences = []
    if set(a) != set(b):
        differences.append(f"run keys differ: {len(set(a) ^ set(b))} not in both")
    worst = 0.0
    for k in sorted(set(a) & set(b)):
        for f in FIELDS:
            if f == "log_z":
                gap = abs(a[k][f] - b[k][f])
                worst = max(worst, gap)
                if not gap <= 1e-9:
                    differences.append(f"{k} log_z differs by {gap}")
            elif a[k].get(f) != b[k].get(f):
                differences.append(f"{k} {f} differs")
    pa, pb = primary(load_run(orig_dir, plan), plan, gt), primary(load_run(rerun_dir, plan), plan, gt)
    mean_gap = abs(pa["mean"] - pb["mean"])
    exact = not differences and mean_gap <= 1e-9
    fallback = mean_gap <= 0.02 and pa["decision"] == pb["decision"]
    record = {
        "label": "clean rerun",
        "environment": "the sealed environment/.venv (uv.lock), no rebuild; PYTHONDONTWRITEBYTECODE=1, python -B, "
                       "PYTHONPYCACHEPREFIX and NUMBA_CACHE_DIR set to empty directories",
        "commands": list(commands),
        "original": orig_dir, "rerun": rerun_dir,
        "compared": [f"every run: {', '.join(FIELDS)}", "primary endpoint mean and decision"],
        "excluded_fields": ["cpu_seconds", "receipt seconds", "progress.jsonl timestamps"],
        "tolerances": {"log_z": 1e-9, "primary_mean": 1e-9, "fallback_primary_mean": 0.02,
                       "fallback": "same decision"},
        "n_runs_compared": len(set(a) & set(b)),
        "max_log_z_gap": worst,
        "primary": {"original": pa["mean"], "rerun": pb["mean"], "gap": mean_gap,
                    "decision_original": pa["decision"], "decision_rerun": pb["decision"]},
        "rule_applied": "exact" if exact else ("fallback" if fallback else "none"),
        "matched": exact or fallback,
        "differences": differences[:50] + ([f"{len(differences) - 50} more"] if len(differences) > 50 else []),
    }
    with open(os.path.join(PKG, out_rel), "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({k: record[k] for k in ("matched", "rule_applied", "n_runs_compared", "max_log_z_gap",
                                              "primary")}, indent=1))
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5], *sys.argv[5:]))
