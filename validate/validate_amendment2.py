"""Validation of the evaluation run after AMENDMENT-2 (earlier runs on evaluation-cohort seeds).

Repeats every check of validate_eval.py on the same run directory. Its exposure check is replaced by checks
against the table in AMENDMENT-2.md: the earlier runs that used a cohort seed, and those whose log Z is
bit-identical to an evaluation run, must each equal the amended list exactly. Earlier records without a dataset
field are classified by their data shape (PROTOCOL.md, Data), so none is skipped. Every contrast is also
recomputed without the exposed clusters. Planted corruptions: the seven of validate_eval.py plus four on the
earlier runs, each of which must break a check that holds on the clean data.

usage: validate_amendment2.py <run_dir> <plan_json> <amendment_md> <out_json>   (paths relative to the package)
"""
import copy
import glob
import gzip
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_eval as ve  # noqa: E402

PKG = ve.PKG
SHAPE = {(768, 9): "pima", (208, 61): "sonar"}  # rows and coefficients, PROTOCOL.md, Data


def earlier_runs():
    out = []
    for path in sorted(glob.glob(os.path.join(PKG, "results", "baseline", "*", "*.jsonl")) +
                       glob.glob(os.path.join(PKG, "results", "dev", "*", "*.jsonl"))):
        if path.endswith("progress.jsonl"):
            continue
        for line in open(path):
            if not line.strip():
                continue
            r = json.loads(line)
            out.append({"file": os.path.relpath(path, PKG), "seed": r.get("seed"), "moves": r.get("moves"),
                        "dataset": r.get("dataset") or SHAPE.get((r.get("n_data"), r.get("dim"))),
                        "log_z": r.get("log_z")})
    return out


def amended_list(text):
    """(file, dataset, moves, seed) -> equal evaluation arm or None, from the AMENDMENT-2 table rows."""
    rows = {}
    for line in text.splitlines():
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if len(cells) != 5 or not cells[0].startswith("results/"):
            continue
        file, ds, moves, seeds, arm = cells
        for s in ve.seeds_of(seeds.replace(" ", "")):
            rows[(file, ds, int(moves), s)] = None if arm == "none" else arm
    return rows


def exposure_checks(earlier, index, listed):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    unknown = [r["file"] for r in earlier if r["dataset"] not in ve.COHORT]
    check("every earlier run record has a known dataset", not unknown,
          f"unclassified: {sorted(set(unknown))}" if unknown else f"{len(earlier)} earlier run records")
    found = {}
    for r in earlier:
        ds, s = r["dataset"], r["seed"]
        if ds not in ve.COHORT or s not in ve.COHORT[ds]:
            continue
        arms = sorted(arm for (d2, arm, m, s2), e in index.items()
                      if (d2, m, s2) == (ds, r["moves"], s) and ve.ok_run(e) and e["log_z"] == r["log_z"])
        key = (r["file"], ds, r["moves"], s)
        found[key] = arms[0] if len(arms) == 1 else (None if not arms else "+".join(arms))
    missing, extra = sorted(set(listed) - set(found)), sorted(set(found) - set(listed))
    check("earlier runs on evaluation-cohort seeds equal the AMENDMENT-2 list exactly", not missing and not extra,
          f"{len(found)} found, {len(listed)} listed; not found: {missing[:5]}; not listed: {extra[:5]}")
    wrong = sorted(f"{k}: found {found[k]}, listed {listed[k]}" for k in set(found) & set(listed)
                   if found[k] != listed[k])
    n_identical = sum(v is not None for v in found.values())
    check("earlier runs bit-identical to an evaluation run equal the AMENDMENT-2 list exactly, arm by arm",
          not wrong and not missing and not extra,
          "; ".join(wrong[:5]) or f"{n_identical} bit-identical, {len(found) - n_identical} with no equal "
                                  f"evaluation run")
    return checks, found


def exposed_seeds(found, dataset, arms):
    return sorted({k[3] for k, arm in found.items() if k[1] == dataset and arm in arms})


def sensitivity(recs, plan, gt, analysis, found):
    sub = copy.deepcopy(recs)
    for rs in sub.values():
        for r in rs:
            r["err_recomputed"] = abs(r["log_z"] - gt[r["dataset"]])
    full = ve.by_key(sub)
    out = {}
    for key in analysis["contrasts"]:
        a, _, b, ds = ("fsess", "vs", "grid", "pima") if key == "primary fsess vs grid" else key.split()
        arm_a = ve.grid_arm(plan, ds) if a == "grid" else a
        arm_b = ve.grid_arm(plan, ds) if b == "grid" else b
        drop = exposed_seeds(found, ds, {arm_a, arm_b})
        c_all = ve.contrast(full, ds, arm_a, arm_b)
        c_sub = ve.contrast({k: v for k, v in full.items() if not (k[0] == ds and k[3] in drop)}, ds, arm_a, arm_b)
        out[key] = {"excluded_seeds": drop, "n_clusters_all": c_all["n_clusters"], "mean_all": c_all["mean"],
                    "decision_all": c_all["decision"], "n_clusters": c_sub["n_clusters"], "mean": c_sub["mean"],
                    "ci95": c_sub["ci95"], "error_ratio": math.exp(c_sub["mean"]), "decision": c_sub["decision"],
                    "decision_unchanged": c_sub["decision"] == c_all["decision"]}
    return out


def all_checks(recs, earlier, plan, analysis, gt, receipts, sealed_ok, listed):
    checks, results, index = ve.run_checks(copy.deepcopy(recs), plan, analysis, gt, receipts, sealed_ok)
    more, found = exposure_checks(earlier, index, listed)
    return checks + more, results, found


def earlier_corruptions(recs):
    def planted(e):
        x = next(r for r in recs["pima-M1-fsess"] if r["seed"] == 3)
        e.append({"file": "results/baseline/replay-1/pima-M1-planted.jsonl", "seed": 3, "moves": 1,
                  "dataset": "pima", "log_z": x["log_z"]})

    def dropped(e):
        e.remove(next(r for r in e if r["dataset"] == "pima" and r["seed"] == 2 and "replay-1" in r["file"]))

    def score(e):
        next(r for r in e if r["dataset"] == "pima" and r["seed"] == 20 and "released_fixed_20" in r["file"])[
            "log_z"] += 1e-6

    def relabel(e):
        g = "results/baseline/replay-1/pima-M1-released_fixed_2.6842105263157894.jsonl"
        h = "results/baseline/replay-1/pima-M1-released_fixed_20.jsonl"
        for r in e:
            r["file"] = {g: h, h: g}.get(r["file"], r["file"])

    return [("membership change: a Pima fsess evaluation result planted in the replay directory", planted),
            ("membership change: the listed Pima grid seed 2 replay run removed", dropped),
            ("score change: the Pima geo seed 20 replay log Z moved by 1e-6", score),
            ("label flip: the Pima grid and geo replay files swapped", relabel)]


def main(run_dir, plan_rel, amendment_rel, out_rel):
    protocol_text = open(os.path.join(PKG, "PROTOCOL.md")).read()
    gt = ve.protocol_constants(protocol_text)
    plan = json.load(open(os.path.join(PKG, plan_rel)))
    analysis = json.load(open(os.path.join(PKG, run_dir, "analysis.json")))
    listed = amended_list(open(os.path.join(PKG, amendment_rel)).read())
    seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    changed = [f for f, h in seal["files"].items() if ve.sha256(os.path.join(PKG, f)) != h]
    sealed_ok = (not changed, f"changed: {changed}" if changed else f"{len(seal['files'])} files match freeze.json")

    inputs = {}
    for f in ["PROTOCOL.md", "results/freeze.json", plan_rel, amendment_rel, os.path.join(run_dir, "analysis.json"),
              "results/extension-validation.json"]:
        inputs[f] = ve.sha256(os.path.join(PKG, f))
    receipts = {}
    for cell in plan["cells"]:
        rel = os.path.join(run_dir, ve.cell_name(cell) + ".jsonl")
        inputs[rel] = ve.sha256(os.path.join(PKG, rel))
        rpath = os.path.join(run_dir, "receipts", ve.cell_name(cell) + ".json.gz")
        if os.path.exists(os.path.join(PKG, rpath)):
            inputs[rpath] = ve.sha256(os.path.join(PKG, rpath))
            receipts[ve.cell_name(cell)] = json.load(gzip.open(os.path.join(PKG, rpath)))
    earlier = earlier_runs()
    for f in sorted({r["file"] for r in earlier}):
        inputs[f] = ve.sha256(os.path.join(PKG, f))

    recs = ve.load_run(run_dir, plan)
    checks, results, found = all_checks(recs, earlier, plan, analysis, gt, receipts, sealed_ok, listed)
    clean_failures = {c["name"] for c in checks if not c["ok"]}

    tests = []
    planned = [(n, fn, "eval") for n, fn in ve.corruptions(recs, plan)] + \
              [(n, fn, "earlier") for n, fn in earlier_corruptions(recs)]
    for name, fn, target in planned:
        bad_recs, bad_earlier = copy.deepcopy(recs), copy.deepcopy(earlier)
        fn(bad_recs if target == "eval" else bad_earlier)
        try:
            bad_checks, _, _ = all_checks(bad_recs, bad_earlier, plan, analysis, gt, receipts, sealed_ok, listed)
            newly = [c["name"] for c in bad_checks if not c["ok"] and c["name"] not in clean_failures]
        except Exception as exc:  # a crash on corrupted input counts as rejection and is recorded as such
            newly = [f"validator raised {type(exc).__name__}"]
        tests.append({"name": name, "rejected": bool(newly), "caught_by": newly})

    p = results["primary fsess vs grid"]
    record = {
        "validator": "validate/validate_amendment2.py",
        "label": "separately implemented local validation",
        "supersedes": "results/extension-validation.json",
        "amendment": amendment_rel,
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
            "without_exposed_clusters": sensitivity(recs, plan, gt, analysis, found),
        },
        "not_checked": "the SMC estimates themselves are not re-derived (PROTOCOL.md, Validation scope)",
    }
    with open(os.path.join(PKG, out_rel), "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in tests), "of": len(tests),
                      "primary": p["mean"], "ci95": p["ci95"],
                      "without_exposed": {k: [v["n_clusters"], round(v["mean"], 4), [round(x, 4) for x in v["ci95"]],
                                              v["decision"], v["decision_unchanged"]]
                                          for k, v in record["recomputed"]["without_exposed_clusters"].items()}},
                     indent=1))
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
