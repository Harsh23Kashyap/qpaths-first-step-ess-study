"""Primary endpoint and secondary measures for the sealed evaluation (see PROTOCOL.md).

Usage: python src/analyze.py <run_dir> [--power]
  default  reads results/eval/<run>/*.jsonl and writes <run_dir>/analysis.json once
  --power  reads a development directory and prints the discriminating-power calculation (writes nothing)
Unit: a (dataset, seed) cluster; D = ln ERR(treatment) - ln ERR(control), averaged over the move settings in the cluster.
"""
import glob
import json
import math
import os
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))), "toolkit"))
from prt import integrity  # noqa: E402

MARGIN = math.log(1.25)
PRECISION_HALF_WIDTH = 0.15
PRIMARY_DATASET = "pima"
GRID_ARM = {"pima": "q:2.6842105263157894", "sonar": "q:2.473684210526316"}


def load(run_dir):
    recs = []
    for path in sorted(glob.glob(os.path.join(run_dir, "*.jsonl"))):
        if os.path.basename(path) == "progress.jsonl":
            continue
        with open(path) as f:
            recs += [json.loads(line) for line in f if line.strip()]
    return recs


def control_of(arm_name, dataset):
    return GRID_ARM[dataset] if arm_name == "grid" else arm_name


def paired(recs, treat, ctrl):
    by = {(r["dataset"], r["moves"], r["arm"], r["seed"]): r for r in recs if "err" in r}
    clusters = {}
    for (ds, m, arm, seed), r in by.items():
        if arm != control_of(treat, ds):
            continue
        c = by.get((ds, m, control_of(ctrl, ds), seed))
        if c is None or r["err"] <= 0 or c["err"] <= 0:
            continue
        clusters.setdefault((ds, seed), []).append(math.log(r["err"]) - math.log(c["err"]))
    n_moves = len({r["moves"] for r in recs})
    return np.array([np.mean(v) for v in clusters.values() if len(v) == n_moves])


def ci(d):
    n = len(d)
    est = float(np.mean(d))
    half = float(stats.t.ppf(0.975, n - 1) * np.std(d, ddof=1) / math.sqrt(n)) if n > 1 else float("inf")
    return est, est - half, est + half, n


def decide(est, lo, hi):
    if hi < 0 and est <= -MARGIN:
        return "treatment better"
    if lo > 0 and est >= MARGIN:
        return "treatment worse"
    if -MARGIN < lo and hi < MARGIN:
        return "tie"
    return "inconclusive"


def cell_table(recs):
    out = {}
    for r in recs:
        if "err" in r:
            out.setdefault(f"{r['dataset']} M{r['moves']} {r['arm']}", []).append(r)
    return {k: {"n": len(v), "median_err": float(np.median([x["err"] for x in v])),
                "median_first_step_ess": float(np.median([x["ess_fraction"][0] for x in v])),
                "median_min_step_ess": float(np.median([min(x["ess_fraction"]) for x in v])),
                "median_code_delta": float(np.median([x["code_delta"] for x in v]))} for k, v in sorted(out.items())}


def analyse(run_dir):
    recs = load(run_dir)
    failed = [r for r in recs if "error" in r or not r.get("finite", False)]
    result = {"n_records": len(recs), "n_failed_or_nonfinite": len(failed), "cells": cell_table(recs), "contrasts": {}}
    contrasts = {"primary fsess vs grid": ("fsess", "grid", (PRIMARY_DATASET,))}
    for t, c in (("fsess", "alg1"), ("fsess", "geo"), ("grid", "geo"), ("alg1", "geo"), ("fsess", "grid")):
        for ds in ("pima", "sonar"):
            contrasts[f"{t} vs {c} {ds}"] = (t, c, (ds,))
    for name, (t, c, keep) in contrasts.items():
        d = paired([r for r in recs if r["dataset"] in keep], t, c)
        if len(d) < 2:
            result["contrasts"][name] = {"n_clusters": int(len(d)), "decision": "inconclusive"}
            continue
        est, lo, hi, n = ci(d)
        result["contrasts"][name] = {"n_clusters": n, "mean_log_ratio": est, "ci95": [lo, hi],
                                     "ratio": math.exp(est), "decision": decide(est, lo, hi),
                                     "n_discordant": int(np.sum(np.abs(d) >= MARGIN))}
    primary = result["contrasts"]["primary fsess vs grid"]
    arms = {"fsess", GRID_ARM[PRIMARY_DATASET]}
    in_primary = [r for r in recs if r["dataset"] == PRIMARY_DATASET and r["arm"] in arms]
    bad = [r for r in in_primary if "error" in r or not r.get("finite", False)]
    fs_ess = [r["ess_fraction"][0] for r in in_primary if r["arm"] == "fsess" and "ess_fraction" in r]
    construction_ok = bool(fs_ess) and abs(float(np.median(fs_ess)) - 0.5) <= 0.01
    primary["failed_fraction"] = len(bad) / max(len(in_primary), 1)
    primary["mechanism_fsess_median_first_step_ess"] = float(np.median(fs_ess)) if fs_ess else None
    if primary.get("decision") != "inconclusive" and (primary["failed_fraction"] > 0.02 or not construction_ok):
        primary["decision"] = "inconclusive"
    elif primary.get("decision") == "tie" and primary["n_discordant"] < 10:
        primary["decision"] = "tie (arms nearly identical)"
    return result


def power(dev_dir):
    recs = load(dev_dir)
    sds = {}
    for ds in ("pima", "sonar"):
        for m in (1, 5):
            for arm in ("geo", GRID_ARM[ds]):
                errs = [r["err"] for r in recs if r["dataset"] == ds and r["moves"] == m and r["arm"] == arm and "err" in r]
                if len(errs) > 1:
                    sds[f"{ds} M{m} {arm}"] = {"n": len(errs), "median_err": float(np.median(errs)),
                                                "sd_log_err": float(np.std(np.log(errs), ddof=1))}
    grid = [r for r in recs if r["dataset"] == PRIMARY_DATASET and r["arm"] == GRID_ARM[PRIMARY_DATASET] and "err" in r]
    clusters = {}
    for r in grid:
        clusters.setdefault(r["seed"], []).append(math.log(r["err"]))
    sd_cluster = float(np.std([np.mean(v) for v in clusters.values()], ddof=1))
    sd_d = math.sqrt(2) * sd_cluster  # two arms treated as independent: no credit taken for pairing
    n_needed = math.ceil((1.96 * sd_d / PRECISION_HALF_WIDTH) ** 2)
    d_grid_geo = paired(recs, "grid", "geo")
    out = {"cells": sds, "primary_dataset": PRIMARY_DATASET, "sd_cluster_mean_log_err_grid": sd_cluster,
           "assumed_sd_of_D": sd_d, "precision_half_width": PRECISION_HALF_WIDTH, "clusters_needed_for_precision": n_needed}
    for ds in ("pima", "sonar"):
        d = paired([r for r in recs if r["dataset"] == ds], "grid", "geo")
        if len(d) > 1:
            est, lo, hi, n = ci(d)
            out[f"grid vs geo {ds} (dev)"] = {"n_clusters": n, "mean_log_ratio": est, "ci95": [lo, hi],
                                              "sd_D": float(np.std(d, ddof=1))}
    out["grid vs geo pooled (dev)"] = dict(zip(["mean_log_ratio", "lo", "hi", "n"], ci(d_grid_geo)))
    return out


def main(argv):
    run_dir = argv[0]
    if "--power" in argv:
        print(json.dumps(power(run_dir), indent=1))
        return 0
    result = analyse(run_dir)
    with integrity.open_new(os.path.join(run_dir, "analysis.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result["contrasts"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
