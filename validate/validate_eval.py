"""Separately implemented validation of one evaluation run directory (PROTOCOL.md, Validation scope).

Reads only raw run records, receipts, the plan, PROTOCOL.md, the seal file and the producer's analysis.json.
Recomputes ERR = |log Z - ground truth|, cell medians, the paired cluster contrasts with 95 percent t intervals,
the protocol's decision rule, the discordant-pair floor and the mechanism checks, then compares them with
analysis.json. Planted corruptions are applied to in-memory copies and must each break at least one check that
holds on the clean data.

usage: validate_eval.py <run_dir> <plan_json> <out_json>   (paths relative to the package)
"""
import copy
import glob
import gzip
import hashlib
import json
import math
import os
import re
import sys

import numpy as np
from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = 1e-9
MARGIN = math.log(1.25)
COHORT = {"pima": range(1, 233), "sonar": range(1, 61)}
DEV = range(9001, 10001)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def protocol_constants(text):
    pima = re.search(r"Pima Indians Diabetes.*?Ground truth log p\(D\) = (-?\d+\.\d+)", text, re.S)
    sonar = re.search(r"Sonar, 208 rows.*?ground truth (-?\d+\.\d+)", text, re.S)
    return {"pima": float(pima.group(1)), "sonar": float(sonar.group(1))}


def seeds_of(text):
    out = []
    for part in text.split(","):
        lo, _, hi = part.partition("-")
        out += list(range(int(lo), int(hi or lo) + 1))
    return out


def cell_name(cell):
    return f"{cell['dataset']}-M{cell['moves']}-{cell['arm'].replace(':', '_')}"


def load_run(run_dir, plan):
    recs = {}
    for cell in plan["cells"]:
        path = os.path.join(PKG, run_dir, cell_name(cell) + ".jsonl")
        with open(path) as f:
            recs[cell_name(cell)] = [json.loads(line) for line in f if line.strip()]
    return recs


def grid_arm(plan, dataset):
    arms = {c["arm"] for c in plan["cells"] if c["dataset"] == dataset and c["arm"].startswith("q:")}
    assert len(arms) == 1
    return arms.pop()


def by_key(recs):
    """(dataset, arm, moves, seed) -> record; duplicates make the key map shorter than the record count."""
    return {(r["dataset"], r["arm"], r["moves"], r["seed"]): r for rs in recs.values() for r in rs}


def ok_run(r):
    return "error" not in r and r.get("log_z") is not None and math.isfinite(r["log_z"])


def contrast(index, dataset, arm_a, arm_b, moves=(1, 5)):
    seeds = sorted({k[3] for k in index if k[0] == dataset})
    d, dropped = [], []
    for s in seeds:
        runs = [(index.get((dataset, arm_a, m, s)), index.get((dataset, arm_b, m, s))) for m in moves]
        if any(a is None or b is None or not ok_run(a) or not ok_run(b) for a, b in runs):
            dropped.append(s)
            continue
        d.append(np.mean([math.log(a["err_recomputed"]) - math.log(b["err_recomputed"]) for a, b in runs]))
    d = np.array(d)
    n = len(d)
    mean = float(d.mean())
    half = float(stats.t.ppf(0.975, n - 1) * d.std(ddof=1) / math.sqrt(n))
    lo, hi = mean - half, mean + half
    if hi < 0 and mean <= -MARGIN:
        decision = "win"
    elif lo > 0 and mean >= MARGIN:
        decision = "loss"
    elif lo > -MARGIN and hi < MARGIN:
        decision = "tie"
    else:
        decision = "inconclusive"
    return {"n_clusters": n, "mean": mean, "ci95": [lo, hi], "half_width": half, "decision": decision,
            "n_discordant": int((np.abs(d) >= MARGIN).sum()), "dropped": dropped, "seeds": seeds}


SAME_DECISION = {"win": {"win", "treatment better"}, "loss": {"loss", "treatment worse"},
                 "tie": {"tie", "arms nearly identical"}, "inconclusive": {"inconclusive"}}


def run_checks(recs, plan, analysis, gt, receipts, sealed_ok):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    check("sealed files unchanged since the seal", sealed_ok[0], sealed_ok[1])

    count_problems = []
    for cell in plan["cells"]:
        name, want = cell_name(cell), seeds_of(cell["seeds"])
        got = [r.get("seed") for r in recs.get(name, [])]
        if sorted(got) != sorted(want) or len(set(got)) != len(got):
            count_problems.append(f"{name}: {len(got)} records, {len(set(got))} distinct seeds, plan {len(want)}")
        wrong = [r.get("seed") for r in recs.get(name, []) if
                 (r.get("dataset"), r.get("moves"), r.get("arm")) != (cell["dataset"], cell["moves"], cell["arm"])]
        if wrong:
            count_problems.append(f"{name}: {len(wrong)} records labelled with another cell")
    total = sum(len(v) for v in recs.values())
    check("run counts and seed sets per cell match the plan", not count_problems,
          "; ".join(count_problems) or f"{len(plan['cells'])} cells, {total} runs")
    check("total runs match analysis.json n_records", total == analysis["n_records"],
          f"{total} recomputed, {analysis['n_records']} reported")

    ident = []
    schedule = np.linspace(0, 1, 10)
    for name, rs in recs.items():
        for r in rs:
            tag = f"{name} seed {r.get('seed')}"
            if not ok_run(r):
                continue
            if r["ground_truth"] != gt[r["dataset"]]:
                ident.append(f"{tag}: ground_truth {r['ground_truth']} is not the protocol constant")
            if abs(r["err"] - abs(r["log_z"] - gt[r["dataset"]])) > TOL:
                ident.append(f"{tag}: err is not |log_z - ground truth|")
            if r["N"] != 10_000 or r["K"] != 10 or len(r["ess_fraction"]) != 9:
                ident.append(f"{tag}: N, K or step count differs from the protocol")
            if np.max(np.abs(np.array(r["exponents"]) - schedule)) > 1e-15:
                ident.append(f"{tag}: exponents are not the fixed linear schedule")
            if abs(r["q"] - (1 - 10 ** (-r["code_delta"]))) > 1e-12:
                ident.append(f"{tag}: q is not 1 - 10^(-delta)")
            arm = r["arm"]
            if arm.startswith("q:") and r["code_delta"] != float(arm[2:]):
                ident.append(f"{tag}: grid arm delta {r['code_delta']} is not {arm[2:]}")
            if arm == "geo" and r["code_delta"] != 20.0:
                ident.append(f"{tag}: geometric arm delta {r['code_delta']}")
            if arm == "fsess" and not (0.0 <= r["code_delta"] <= 18.0 or r["code_delta"] == 20.0):
                ident.append(f"{tag}: fsess delta outside [0, 18]")
            if not all(0 < e <= 1 + 1e-12 for e in r["ess_fraction"]):
                ident.append(f"{tag}: ESS fraction outside (0, 1]")
            if r.get("finite") is not True:
                ident.append(f"{tag}: finite flag disagrees with a finite log_z")
    check("per-run identities (ERR, ground truth, schedule, q(delta), arm deltas, ESS range)", not ident,
          "; ".join(ident[:5]) + (f"; {len(ident)} problems" if ident else "every run"))

    for rs in recs.values():
        for r in rs:
            if ok_run(r):
                r["err_recomputed"] = abs(r["log_z"] - gt[r["dataset"]])
    index = by_key(recs)

    failed = [k for k, r in index.items() if not ok_run(r)]
    primary_runs = [k for k in index if k[0] == "pima" and k[1] in ("fsess", grid_arm(plan, "pima"))]
    frac = sum(k in failed for k in primary_runs) / max(len(primary_runs), 1)
    check("failed or non-finite primary-arm runs at most 2 percent", frac <= 0.02,
          f"{len(failed)} failed runs overall; primary-arm fraction {frac}")

    cell_problems = []
    for cell in plan["cells"]:
        key = f"{cell['dataset']} M{cell['moves']} {cell['arm']}"
        rs = [r for r in recs.get(cell_name(cell), []) if ok_run(r)]
        mine = {"n": len(rs), "median_err": float(np.median([r["err_recomputed"] for r in rs])),
                "median_first_step_ess": float(np.median([r["ess_fraction"][0] for r in rs])),
                "median_min_step_ess": float(np.median([min(r["ess_fraction"]) for r in rs])),
                "median_code_delta": float(np.median([r["code_delta"] for r in rs]))}
        rep = analysis["cells"].get(key, {})
        for field, value in mine.items():
            if field not in rep or abs(rep[field] - value) > TOL:
                cell_problems.append(f"{key} {field}: recomputed {value}, reported {rep.get(field)}")
    check("cell n, median ERR, ESS and delta medians match analysis.json", not cell_problems,
          "; ".join(cell_problems[:5]) or f"{len(plan['cells'])} cells x 5 fields")

    results = {}
    contrast_problems = []
    for key, rep in analysis["contrasts"].items():
        if key == "primary fsess vs grid":
            a, b, ds = "fsess", "grid", "pima"
        else:
            a, _, b, ds = key.split()
        arm_a = grid_arm(plan, ds) if a == "grid" else a
        arm_b = grid_arm(plan, ds) if b == "grid" else b
        c = contrast(index, ds, arm_a, arm_b)
        results[key] = c
        diffs = [abs(c["mean"] - rep["mean_log_ratio"]), abs(c["ci95"][0] - rep["ci95"][0]),
                 abs(c["ci95"][1] - rep["ci95"][1]), abs(math.exp(c["mean"]) - rep["ratio"])]
        if max(diffs) > TOL or c["n_clusters"] != rep["n_clusters"] or c["n_discordant"] != rep["n_discordant"] \
                or rep["decision"] not in SAME_DECISION[c["decision"]]:
            contrast_problems.append(f"{key}: recomputed mean {c['mean']} ci {c['ci95']} n {c['n_clusters']} "
                                     f"discordant {c['n_discordant']} {c['decision']}; reported "
                                     f"{rep['mean_log_ratio']} {rep['ci95']} {rep['n_clusters']} "
                                     f"{rep['n_discordant']} {rep['decision']}")
    check("every contrast (mean, interval, ratio, clusters, discordant pairs, decision) matches analysis.json",
          not contrast_problems, "; ".join(contrast_problems[:3]) or f"{len(results)} contrasts")

    p = results["primary fsess vs grid"]
    check("primary cohort is Pima seeds 1 to 232, 232 clusters, no cluster dropped",
          p["seeds"] == list(COHORT["pima"]) and p["n_clusters"] == 232 and not p["dropped"],
          f"{p['n_clusters']} clusters, dropped {p['dropped']}")
    check("precision floor: primary half-width at most 0.15", p["half_width"] <= 0.15, f"half-width {p['half_width']}")
    check("discordant-pair floor: at least 10 primary clusters with |D| >= ln 1.25", p["n_discordant"] >= 10,
          f"{p['n_discordant']} of {p['n_clusters']}")

    fs = [r["ess_fraction"][0] for r in recs.get("pima-M1-fsess", []) + recs.get("pima-M5-fsess", []) if ok_run(r)]
    med = float(np.median(fs))
    check("mechanism construction: fsess median first-step ESS fraction on Pima within 0.50 +/- 0.01",
          abs(med - 0.5) <= 0.01, f"median {med} over {len(fs)} runs; reported "
          f"{analysis['contrasts']['primary fsess vs grid'].get('mechanism_fsess_median_first_step_ess')}")
    g = grid_arm(plan, "pima").replace(":", "_")
    gr = [r["ess_fraction"][0] for r in recs.get(f"pima-M1-{g}", []) + recs.get(f"pima-M5-{g}", []) if ok_run(r)]
    gmed = float(np.median(gr))
    check("lever: grid median first-step ESS fraction on Pima is outside 0.4 to 0.6", not 0.4 <= gmed <= 0.6,
          f"median {gmed} over {len(gr)} runs")

    seed_problems = [f"{k}" for k in index if k[3] not in COHORT[k[0]] or k[3] in DEV]
    check("every run seed is in the protocol cohort and outside the development slice", not seed_problems,
          "; ".join(map(str, seed_problems[:5])) or "Pima 1 to 232, Sonar 1 to 60")

    rec_problems = []
    for cell in plan["cells"]:
        rc = receipts.get(cell_name(cell))
        if rc is None:
            rec_problems.append(f"{cell_name(cell)}: no receipt")
            continue
        cmd = rc["cmd"]
        want = ["--phase", "eval", "--dataset", cell["dataset"], "--moves", str(cell["moves"]), "--arm", cell["arm"],
                "--seeds", cell["seeds"]]
        if rc["returncode"] != 0 or rc["timed_out"] or any(cmd[cmd.index(w) + 1] != want[i + 1]
                                                          for i, w in enumerate(want) if i % 2 == 0):
            rec_problems.append(f"{cell_name(cell)}: receipt disagrees with the cell or failed")
    check("one successful receipt per cell, command matching the cell", not rec_problems,
          "; ".join(rec_problems[:5]) or f"{len(plan['cells'])} receipts")
    return checks, results, index


def pre_seal_exposure(index):
    """Earlier local runs (baseline and development directories) whose log Z equals an evaluation run's."""
    exposed, overlap = [], 0
    for path in sorted(glob.glob(os.path.join(PKG, "results", "baseline", "*", "*.jsonl")) +
                       glob.glob(os.path.join(PKG, "results", "dev", "*", "*.jsonl"))):
        if path.endswith("progress.jsonl"):
            continue
        for line in open(path):
            r = json.loads(line)
            ds, s = r.get("dataset"), r.get("seed")
            if ds not in COHORT or s not in COHORT[ds]:
                continue
            overlap += 1
            for (d2, arm, m, s2), e in index.items():
                if (d2, m, s2) == (ds, r.get("moves"), s) and ok_run(e) and e["log_z"] == r.get("log_z"):
                    exposed.append({"file": os.path.relpath(path, PKG), "seed": s, "moves": m, "eval_arm": arm})
    return overlap, exposed


def corruptions(recs, plan):
    def reorder(r):
        rs = r["pima-M1-fsess"]
        vals = [(x["log_z"], x["err"]) for x in rs]
        vals = vals[1:] + vals[:1]
        for x, (lz, e) in zip(rs, vals):
            x["log_z"], x["err"] = lz, e

    def score_change(r):
        x = r["pima-M1-" + grid_arm(plan, "pima").replace(":", "_")][0]
        x["log_z"] += 0.5

    def score_change_consistent(r):
        x = r["pima-M5-fsess"][3]
        x["log_z"] -= 2.0
        x["err"] = abs(x["log_z"] - x["ground_truth"])

    def membership_drop(r):
        r["pima-M5-fsess"].pop()

    def membership_swap(r):
        r["sonar-M1-geo"][0]["seed"] = 61

    def label_flip(r):
        g = "pima-M1-" + grid_arm(plan, "pima").replace(":", "_")
        a = next(x for x in r["pima-M1-fsess"] if x["seed"] == 1)
        b = next(x for x in r[g] if x["seed"] == 1)
        keep = {k: a[k] for k in ("log_z", "err", "code_delta", "q", "ess_fraction")}
        for k in keep:
            a[k], b[k] = b[k], keep[k]

    def file_label_flip(r):
        g = "pima-M5-" + grid_arm(plan, "pima").replace(":", "_")
        r["pima-M5-fsess"], r[g] = r[g], r["pima-M5-fsess"]

    return [("reorder: seed-to-result mapping rotated in the Pima M1 fsess cell", reorder),
            ("score change: one Pima grid log Z moved by 0.5, err left as is", score_change),
            ("score change: one Pima fsess log Z moved by 2.0 with err recomputed", score_change_consistent),
            ("membership change: one Pima M5 fsess run dropped", membership_drop),
            ("membership change: a Sonar run moved to seed 61, outside the cohort", membership_swap),
            ("label flip: fsess and grid results swapped for Pima seed 1 at M = 1", label_flip),
            ("label flip: Pima M5 fsess and grid files swapped", file_label_flip)]


def main(run_dir, plan_rel, out_rel):
    protocol_text = open(os.path.join(PKG, "PROTOCOL.md")).read()
    gt = protocol_constants(protocol_text)
    plan = json.load(open(os.path.join(PKG, plan_rel)))
    analysis_path = os.path.join(PKG, run_dir, "analysis.json")
    analysis = json.load(open(analysis_path))
    seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    changed = [f for f, h in seal["files"].items() if sha256(os.path.join(PKG, f)) != h]
    sealed_ok = (not changed, f"changed: {changed}" if changed else f"{len(seal['files'])} files match freeze.json")

    inputs = {}
    for f in ["PROTOCOL.md", "results/freeze.json", plan_rel, os.path.join(run_dir, "analysis.json")]:
        inputs[f] = sha256(os.path.join(PKG, f))
    receipts = {}
    for cell in plan["cells"]:
        rel = os.path.join(run_dir, cell_name(cell) + ".jsonl")
        inputs[rel] = sha256(os.path.join(PKG, rel))
        rpath = os.path.join(run_dir, "receipts", cell_name(cell) + ".json.gz")
        if os.path.exists(os.path.join(PKG, rpath)):
            inputs[rpath] = sha256(os.path.join(PKG, rpath))
            receipts[cell_name(cell)] = json.load(gzip.open(os.path.join(PKG, rpath)))

    recs = load_run(run_dir, plan)
    checks, results, index = run_checks(copy.deepcopy(recs), plan, analysis, gt, receipts, sealed_ok)

    overlap, exposed = pre_seal_exposure(index)
    checks.append({"name": "no evaluation-cohort result was computed before the seal (PROTOCOL.md, Status at "
                           "registration: nothing in the cohort has been run by any arm)",
                   "ok": not exposed,
                   "detail": f"{overlap} earlier local runs use a cohort seed; {len(exposed)} of them have a log Z "
                             f"bit-identical to an evaluation run: " + "; ".join(
                                 sorted({f"{e['file']} -> {e['eval_arm']} M{e['moves']}" for e in exposed}))})
    primary_arms = ("fsess", grid_arm(plan, "pima"))
    exposed_pima = sorted({e["seed"] for e in exposed if "pima" in e["file"] and e["eval_arm"] in primary_arms})
    p = results["primary fsess vs grid"]
    sub = copy.deepcopy(recs)
    for rs in sub.values():
        for r in rs:
            r["err_recomputed"] = abs(r["log_z"] - gt[r["dataset"]])
    idx = {k: v for k, v in by_key(sub).items() if not (k[0] == "pima" and k[3] in exposed_pima)}
    sens = contrast(idx, "pima", "fsess", grid_arm(plan, "pima"))

    clean_failures = {c["name"] for c in checks if not c["ok"]}
    tests = []
    for name, fn in corruptions(recs, plan):
        bad = copy.deepcopy(recs)
        fn(bad)
        try:
            bad_checks, _, _ = run_checks(bad, plan, analysis, gt, receipts, sealed_ok)
            newly = [c["name"] for c in bad_checks if not c["ok"] and c["name"] not in clean_failures]
        except Exception as exc:  # a crash on corrupted input also counts as rejection, recorded as such
            newly = [f"validator raised {type(exc).__name__}"]
        tests.append({"name": name, "rejected": bool(newly), "caught_by": newly})

    record = {
        "validator": "validate/validate_eval.py",
        "label": "separately implemented local validation",
        "run_dir": run_dir,
        "inputs": inputs,
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {
            "primary_endpoint": p["mean"],
            "primary_ci95": p["ci95"],
            "primary_error_ratio": math.exp(p["mean"]),
            "primary_decision": p["decision"],
            "primary_n_clusters": p["n_clusters"],
            "primary_n_discordant": p["n_discordant"],
            "contrasts": {k: {f: v[f] for f in ("n_clusters", "mean", "ci95", "decision", "n_discordant")}
                          for k, v in results.items()},
            "sensitivity_primary_without_exposed_pima_seeds": {
                "excluded_seeds": exposed_pima, "n_clusters": sens["n_clusters"], "mean": sens["mean"],
                "ci95": sens["ci95"], "decision": sens["decision"]},
        },
        "not_checked": "the SMC estimates themselves are not re-derived (PROTOCOL.md, Validation scope)",
    }
    with open(os.path.join(PKG, out_rel), "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in tests), "of": len(tests),
                      "primary": record["recomputed"]["primary_endpoint"],
                      "ci95": record["recomputed"]["primary_ci95"],
                      "sensitivity": record["recomputed"]["sensitivity_primary_without_exposed_pima_seeds"]},
                     indent=1))
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
