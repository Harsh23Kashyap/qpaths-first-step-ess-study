"""Run one cell of the q-path SMC tempering experiment (arXiv 2107.00745, Section 7.1, fixed linear schedule).

A cell is one dataset, one number of Metropolis moves per temperature, one arm and a list of seeds.
Arms:
  geo      geometric path (upstream code delta 20, q = 1)
  q:<d>    q-path with q = 1 - 10**(-d), d fixed before the run
  alg1     q from the authors' Algorithm 1 as released (upstream qhelpers.learn_delta) on the initial particles
  fsess    q chosen so the incremental weights of the first fixed-schedule step have ESS = ESSrmin * N
  released:<mode>:<d>  the upstream AdaptiveTempering exactly as released (mode such as fixed or q_init_fixed_beta)
The SMC sampler, the q-path weights and the data loaders are the authors' code at UPSTREAM_COMMIT.
Phase replay runs only released arms (for the released-output check); phase dev runs only geo and q:<d> on
development seeds; both only before the seal. Phase eval needs an intact seal.
"""
import argparse
import json
import os
import random
import subprocess
import sys
import time

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np  # noqa: E402
from scipy.optimize import brentq  # noqa: E402

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
UPSTREAM_REPO = os.path.join(PKG, "private", "code", "qpaths")
UPSTREAM = os.path.join(UPSTREAM_REPO, "smc")
UPSTREAM_COMMIT = "6cdf83828845f13b20d8d8ae91035b01520d284a"
SHIMS = os.path.join(PKG, "src", "qpaths_shims")
SEAL = os.path.join(PKG, "results", "freeze.json")
GT = {"pima": -391.4943977001596, "sonar": -123.66725198734291}
DATASET_CLASS = {"pima": "Pima", "sonar": "Sonar"}
DEV_SEEDS = range(9001, 10001)
EVAL_SEEDS = range(1, 1001)
GEO_DELTA = 20.0

sys.path.insert(0, os.path.join(ROOT, "toolkit"))
from prt import integrity  # noqa: E402


def check_upstream():
    head = subprocess.run(["git", "-C", UPSTREAM_REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", UPSTREAM_REPO, "status", "--porcelain", "--untracked-files=no"],
                           capture_output=True, text=True).stdout.strip()
    if head != UPSTREAM_COMMIT or dirty:
        raise SystemExit(f"upstream clone is not the pinned commit or has local edits (HEAD {head!r})")


def load_upstream():
    # Upstream as_2d_array calls theta.view(np.float); the alias meant the builtin float and NumPy 1.24 removed it.
    np.float = float
    for path in (SHIMS, UPSTREAM):
        if path not in sys.path:
            sys.path.insert(0, path)
    from src import particles, qhelpers
    from src.particles import datasets, distributions, smc_samplers
    return particles, qhelpers, datasets, distributions, smc_samplers


def parse_seeds(text):
    seeds = []
    for part in text.split(","):
        lo, _, hi = part.partition("-")
        seeds += list(range(int(lo), int(hi or lo) + 1))
    return seeds


def check_phase(phase, arm, seeds, out_dir):
    out_dir = os.path.abspath(out_dir)
    if phase == "replay":
        if os.path.exists(SEAL):
            raise SystemExit("replay runs are for before the seal; a seal exists")
        if not arm.startswith("released:") or not out_dir.startswith(os.path.join(PKG, "results", "baseline")):
            raise SystemExit("replay runs use released:<mode>:<delta> arms and write under results/baseline/")
    elif phase == "dev":
        if os.path.exists(SEAL):
            raise SystemExit("dev runs are for before the seal; a seal exists")
        if not (arm == "geo" or arm.startswith("q:")):
            raise SystemExit(f"arm {arm} is part of the sealed extension and does not run in the dev phase")
        if not set(seeds) <= set(DEV_SEEDS) or not out_dir.startswith(os.path.join(PKG, "results", "dev")):
            raise SystemExit("dev runs use development seeds 9001 to 10000 and write under results/dev/")
    elif phase == "eval":
        if not os.path.exists(SEAL):
            raise SystemExit("no seal at results/freeze.json; seal PROTOCOL.md and the runners first")
        if not os.path.exists(os.path.join(PKG, "AMENDMENT-1.md")):
            raise SystemExit("baseline verdict is 'not reproduced'; AMENDMENT-1.md must record the investigation first")
        changed = integrity.check_seal(PKG)
        if changed:
            raise SystemExit("seal check failed: " + "; ".join(changed))
        if not set(seeds) <= set(EVAL_SEEDS) or not out_dir.startswith(os.path.join(PKG, "results", "eval")):
            raise SystemExit("evaluation runs use seeds 1 to 1000 and write under results/eval/")
    else:
        raise SystemExit(f"unknown phase {phase}")


def fsess_delta(qhelpers, llik, beta1, ess_rmin):
    """Code delta whose q makes the first step's incremental weights reach ESS = ess_rmin * N."""
    n = llik.shape[0]

    def gap(d):
        q = qhelpers.delta_to_q(d)
        return qhelpers.essl(qhelpers.qdiff(llik, beta1, 0.0, q, q)) / n - ess_rmin

    if gap(18.0) >= 0:
        return GEO_DELTA
    if gap(0.0) < 0:
        return 0.0
    return float(brentq(gap, 0.0, 18.0, xtol=1e-8))


def alg1_delta(qhelpers, llik, ess_rmin, restarts):
    _, d = qhelpers.learn_delta(llik, 0.0, ess_rmin * llik.shape[0], 1e-12, restarts=restarts)
    return float(d)


def make_tempering_class(smc_samplers, qhelpers):
    class ChosenQTempering(smc_samplers.AdaptiveTempering):
        """Upstream fixed-schedule tempering; an optional rule sets q from the initial particles before the first weight."""

        def __init__(self, model, args, rule=None, **kwargs):
            super().__init__(model, args, **kwargs)
            self.rule = rule

        def logG(self, t, xp, x):
            if t == 0 and self.rule is not None:
                # The rule may draw random numbers (Algorithm 1 restarts); restoring the state keeps every arm on the
                # same random stream for a given seed.
                state = np.random.get_state()
                d = self.rule(x.llik)
                np.random.set_state(state)
                self.delta, self.q = d, qhelpers.delta_to_q(d)
                self.deltahist.append(d)
            return super().logG(t, xp, x)

    return ChosenQTempering


def run_one(dataset, moves, arm, seed, n_particles=10_000, k=10, ess_rmin=0.5, alg1_restarts=100):
    particles, qhelpers, datasets, distributions, smc_samplers = load_upstream()
    data = getattr(datasets, DATASET_CLASS[dataset])().data.copy()
    n_data, p = data.shape
    random.seed(seed)
    np.random.seed(seed)
    np.random.shuffle(data)  # as upstream does before every run; the likelihood is a sum, so only rounding changes

    prior = distributions.StructDist({"beta": distributions.MvNormal(scale=5.0, cov=np.eye(p))})

    class LogisticRegression(smc_samplers.StaticModel):
        def loglik(self, theta, t=None):
            lin = self.data @ theta["beta"].T
            return -np.logaddexp(0.0, -lin).sum(0)

    schedule = np.linspace(0, 1, k)[1:]
    args = argparse.Namespace(adaptive="fixed", schedule=schedule, q_init_restarts=alg1_restarts)
    if arm == "geo":
        delta, rule = GEO_DELTA, None
    elif arm.startswith("q:"):
        delta, rule = float(arm[2:]), None
    elif arm == "alg1":
        delta, rule = GEO_DELTA, lambda llik: alg1_delta(qhelpers, llik, ess_rmin, alg1_restarts)
    elif arm == "fsess":
        delta, rule = GEO_DELTA, lambda llik: fsess_delta(qhelpers, llik, schedule[0], ess_rmin)
    elif arm.startswith("released:"):
        _, mode, d = arm.split(":")
        args.adaptive, delta, rule = mode, float(d), None
    else:
        raise ValueError(f"unknown arm {arm}")

    model = LogisticRegression(data=data, prior=prior)
    fk = make_tempering_class(smc_samplers, qhelpers)(model, args, rule=rule, ESSrmin=ess_rmin,
                                                       mh_options={"nsteps": moves}, delta=delta)
    pf = particles.SMC(N=n_particles, fk=fk, ESSrmin=1.0, verbose=False)
    started = time.process_time()
    pf.run()
    log_z = float(pf.logLt)
    return {
        "dataset": dataset, "moves": moves, "arm": arm, "seed": seed, "N": n_particles, "K": k,
        "n_data": n_data, "dim": p, "code_delta": float(fk.delta), "q": float(fk.q),
        "log_z": log_z, "ground_truth": GT[dataset], "err": abs(log_z - GT[dataset]),
        "ess_fraction": [float(e) / n_particles for e in pf.summaries.ESSs],
        "exponents": [float(b) for b in pf.X.exponents],
        "cpu_seconds": round(time.process_time() - started, 3),
        "finite": bool(np.isfinite(log_z)),
    }


def _worker(job):
    try:
        return run_one(**job)
    except Exception as exc:  # a failed run is kept as a record, never dropped
        return dict(job, error=f"{type(exc).__name__}: {exc}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--phase", required=True, choices=["replay", "dev", "eval"])
    ap.add_argument("--dataset", required=True, choices=sorted(GT))
    ap.add_argument("--moves", type=int, required=True)
    ap.add_argument("--arm", required=True)
    ap.add_argument("--seeds", required=True, help="for example 9001-9005 or 1-40")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--particles", type=int, default=10_000)
    ap.add_argument("--alg1-restarts", type=int, default=100)
    ap.add_argument("--jobs", type=int, default=12)
    a = ap.parse_args(argv)

    seeds = parse_seeds(a.seeds)
    check_phase(a.phase, a.arm, seeds, a.out_dir)
    check_upstream()
    name = f"{a.dataset}-M{a.moves}-{a.arm.replace(':', '_')}"
    jobs = [dict(dataset=a.dataset, moves=a.moves, arm=a.arm, seed=s, n_particles=a.particles,
                 alg1_restarts=a.alg1_restarts) for s in seeds]
    from multiprocessing import get_context

    with integrity.open_new(os.path.join(a.out_dir, f"{name}.jsonl")) as out, \
            get_context("spawn").Pool(min(a.jobs, len(jobs))) as pool:
        for rec in pool.imap_unordered(_worker, jobs):
            out.write(json.dumps(rec) + "\n")
            out.flush()
            integrity.append_progress(os.path.join(a.out_dir, "progress.jsonl"),
                                      {"cell": name, "seed": rec["seed"], "err": rec.get("err"),
                                       "error": rec.get("error"), "at": time.strftime("%H:%M:%S")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
