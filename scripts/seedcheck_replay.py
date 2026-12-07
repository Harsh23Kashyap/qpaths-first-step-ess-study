"""Baseline investigation, step 1 and 2 (PROTOCOL.md, Failure handling): replay the released Sonar Q-PATH (ESS) runs.

Follows the upstream run loop (ssm_sampler_experiments._inner at commit 6cdf838) line by line: copy the data, seed with a
reimplementation of the helper's seed_all, shuffle with numpy.random.shuffle, upstream AdaptiveTempering, particles.SMC
with ESSrmin = 1 and moments = True. Standalone and Python 3.8 compatible, so the same file runs in the current stack and
in a 2021-era stack. Writes one JSONL file (exclusive create) and appends to progress.jsonl.
"""
import argparse
import json
import os
import platform
import random
import sys
import time

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np  # noqa: E402
import scipy  # noqa: E402

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPSTREAM = os.path.join(PKG, "private", "code", "qpaths", "smc")
SHIMS = os.path.join(PKG, "src", "qpaths_shims")


def seed_all(seed):
    # The helper (2021-05-19 and current versions) seeds numpy's global state and the stdlib random module, then torch.
    # torch is not used by the SMC code, so it is left out.
    np.random.seed(seed)
    random.seed(seed)


def replay_one(seed, restarts, moves=1, k=10, n_particles=10000, ess_rmin=0.5):
    if not hasattr(np, "float") or np.float is not float:
        np.float = float
    for path in (SHIMS, UPSTREAM):
        if path not in sys.path:
            sys.path.insert(0, path)
    from src import particles
    from src.particles import datasets, distributions, smc_samplers

    data = datasets.Sonar().data
    n_data, p = data.shape
    prior = distributions.StructDist({"beta": distributions.MvNormal(scale=5.0, cov=np.eye(p))})

    class LogisticRegression(smc_samplers.StaticModel):
        def loglik(self, theta, t=None):
            lin = self.data @ theta["beta"].T
            return -np.logaddexp(0.0, -lin).sum(0)

    args = argparse.Namespace(adaptive="q_init_fixed_beta", schedule=np.linspace(0, 1, k)[1:],
                              q_init_restarts=restarts)
    data_copy = data.copy()
    seed_all(seed)
    np.random.shuffle(data_copy)
    model = LogisticRegression(data=data_copy, prior=prior)
    fk = smc_samplers.AdaptiveTempering(model, args, ESSrmin=ess_rmin, mh_options={"nsteps": moves}, delta=20)
    pf = particles.SMC(N=n_particles, fk=fk, ESSrmin=1.0, moments=True, verbose=False)
    started = time.process_time()
    pf.run()
    return {
        "seed": seed, "moves": moves, "restarts": restarts, "N": n_particles, "dim": p, "n_data": n_data,
        "delta": float(pf.fk.delta), "q": float(pf.fk.q), "log_z": float(pf.logLt),
        "ess_first": float(pf.summaries.ESSs[0]), "ess": [float(e) for e in pf.summaries.ESSs],
        "cpu_seconds": round(time.process_time() - started, 3),
        "python": platform.python_version(), "machine": platform.machine(),
        "numpy": np.__version__, "scipy": scipy.__version__,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seeds", default="0,20,40")
    ap.add_argument("--restarts", type=int, default=500)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    progress = os.path.join(os.path.dirname(os.path.abspath(a.out)), "progress.jsonl")
    with open(a.out, "x") as out:
        for seed in [int(s) for s in a.seeds.split(",")]:
            try:
                rec = replay_one(seed, a.restarts)
            except Exception as exc:  # kept as a record
                rec = {"seed": seed, "error": "%s: %s" % (type(exc).__name__, exc)}
            out.write(json.dumps(rec) + "\n")
            out.flush()
            with open(progress, "a") as f:
                f.write(json.dumps({"file": os.path.basename(a.out), "seed": seed, "log_z": rec.get("log_z"),
                                    "error": rec.get("error"), "at": time.strftime("%H:%M:%S")}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
