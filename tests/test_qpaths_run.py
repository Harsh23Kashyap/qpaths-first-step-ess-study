import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import analyze  # noqa: E402
import qpaths_run as r  # noqa: E402

_, QH, _, _, SSP = r.load_upstream()


def _ess_fraction(llik, beta1, d):
    q = QH.delta_to_q(d)
    return QH.essl(QH.qdiff(llik, beta1, 0.0, q, q)) / llik.shape[0]


def test_fsess_hits_target_ess():
    llik = -np.random.default_rng(0).gamma(4.0, 500.0, size=10_000)  # log-likelihoods of a logistic model are negative
    d = r.fsess_delta(QH, llik, 1 / 9, 0.5)
    assert 0.0 < d < 18.0
    assert abs(_ess_fraction(llik, 1 / 9, d) - 0.5) < 1e-4


def test_fsess_keeps_geometric_when_already_above_target():
    llik = np.full(1000, -5.0)
    assert r.fsess_delta(QH, llik, 1 / 9, 0.5) == r.GEO_DELTA


def test_rule_does_not_shift_the_random_stream():
    cls = r.make_tempering_class(SSP, QH)

    class Model:
        pass

    args = type("A", (), {"adaptive": "fixed", "schedule": np.linspace(0, 1, 10)[1:], "q_init_restarts": 0})()
    fk = cls(Model(), args, rule=lambda llik: float(np.random.normal() * 0 + 3.0), ESSrmin=0.5, mh_options={"nsteps": 1})
    x = SSP.AdaptiveTemperingParticles(theta=np.zeros(4, dtype=[("beta", float, 2)]))
    x.llik, x.lprior, x.lpost = np.zeros(4), np.zeros(4), np.zeros(4)
    np.random.seed(5)
    before = np.random.get_state()[1].copy()
    fk.logG(0, None, x)
    assert np.array_equal(np.random.get_state()[1], before)
    assert fk.q == QH.delta_to_q(3.0)


def test_same_seed_same_result_and_finite():
    a = r.run_one("pima", 1, "geo", 9001, n_particles=200)
    b = r.run_one("pima", 1, "geo", 9001, n_particles=200)
    assert a["finite"] and a["log_z"] == b["log_z"]
    assert a["dim"] == 9 and a["n_data"] == 768 and len(a["exponents"]) == 10


def test_phase_rules():
    with pytest.raises(SystemExit):
        r.check_phase("dev", "fsess", [9001], os.path.join(r.PKG, "results", "dev", "x"))
    with pytest.raises(SystemExit):
        r.check_phase("dev", "geo", [1], os.path.join(r.PKG, "results", "dev", "x"))
    with pytest.raises(SystemExit):
        r.check_phase("eval", "geo", [9001], os.path.join(r.PKG, "results", "eval", "x"))
    with pytest.raises(SystemExit):
        r.check_phase("replay", "geo", [0], os.path.join(r.PKG, "results", "baseline", "x"))


def test_eval_refuses_without_intact_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(r, "SEAL", str(tmp_path / "missing.json"))
    with pytest.raises(SystemExit, match="no seal"):
        r.check_phase("eval", "fsess", [1], os.path.join(r.PKG, "results", "eval", "x"))


def test_outputs_are_never_overwritten(tmp_path):
    path = tmp_path / "cell.jsonl"
    with r.integrity.open_new(str(path)) as f:
        f.write("{}\n")
    with pytest.raises(FileExistsError):
        r.integrity.open_new(str(path))


def test_decision_rule():
    margin = analyze.MARGIN
    assert analyze.decide(-0.5, -0.7, -0.3) == "treatment better"
    assert analyze.decide(0.5, 0.3, 0.7) == "treatment worse"
    assert analyze.decide(0.01, -margin / 2, margin / 2) == "tie"
    assert analyze.decide(0.0, -1.0, 1.0) == "inconclusive"
