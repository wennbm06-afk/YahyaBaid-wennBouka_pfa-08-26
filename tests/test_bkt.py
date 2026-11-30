"""Tests BKT : exemple numérique calculé à la main et absence de fuite temporelle (R4, R5)."""
import numpy as np
import pandas as pd
import pytest

from pfa08.knowledge_tracing.baselines import compteurs_causaux
from pfa08.knowledge_tracing.bkt import BKT, ParametresBKT, _matrice, _predire_matrice, trace_sequence

P = ParametresBKT(L0=0.3, T=0.1, G=0.2, S=0.1)


def test_exemple_numerique_sequence_A():
    # Séquence A = (1, 0, 1). Valeurs calculées à la main (docs/note_bkt.md, section 3).
    r = trace_sequence(np.array([1, 0, 1]), P)
    assert r["p"][0] == pytest.approx(0.41, abs=1e-6)          # 0.3*0.9 + 0.7*0.2
    assert r["posterior"][0] == pytest.approx(0.27 / 0.41, abs=1e-6)  # 0.658537
    assert r["prior"][1] == pytest.approx(0.692683, abs=1e-6)
    assert r["p"][1] == pytest.approx(0.684878, abs=1e-6)
    assert r["posterior"][1] == pytest.approx(0.219814, abs=1e-6)
    assert r["prior"][2] == pytest.approx(0.297833, abs=1e-6)
    assert r["p"][2] == pytest.approx(0.408483, abs=1e-6)


def test_exemple_numerique_sequence_B():
    # Séquence B = (0, 0, 1, 1)
    r = trace_sequence(np.array([0, 0, 1, 1]), P)
    np.testing.assert_allclose(r["p"], [0.41, 0.302034, 0.283157, 0.507879], atol=1e-6)


def test_causalite_prediction_independante_de_la_reponse_courante():
    rng = np.random.default_rng(0)
    for _ in range(50):
        c = rng.integers(0, 2, size=12)
        t = int(rng.integers(0, 12))
        c2 = c.copy()
        c2[t:] = 1 - c2[t:]                    # on modifie C_t et tout le futur
        p1 = trace_sequence(c, P)["p"]
        p2 = trace_sequence(c2, P)["p"]
        np.testing.assert_allclose(p1[: t + 1], p2[: t + 1])   # p_1..p_t inchangés


def test_version_vectorisee_identique_a_la_reference():
    seqs = [np.array([1, 0, 1]), np.array([0, 0, 1, 1]), np.array([1])]
    C, M = _matrice(seqs)
    Pm = _predire_matrice(C, M, P.as_array())
    for i, s in enumerate(seqs):
        np.testing.assert_allclose(Pm[i, : len(s)], trace_sequence(s, P)["p"], atol=1e-9)


def test_estimation_retrouve_des_parametres_simules():
    vrai = ParametresBKT(0.25, 0.15, 0.2, 0.1)
    rng = np.random.default_rng(1)
    seqs = []
    for _ in range(800):
        m = rng.random() < vrai.L0
        s = []
        for _ in range(15):
            s.append(int(rng.random() < (1 - vrai.S if m else vrai.G)))
            m = m or rng.random() < vrai.T
        seqs.append(np.array(s))
    est = BKT().fit({1: seqs}).parametres(1)
    assert abs(est.T - vrai.T) < 0.05 and abs(est.G - vrai.G) < 0.05 and abs(est.S - vrai.S) < 0.05


def test_compteurs_k0b_causaux():
    df = pd.DataFrame({"user_id": [1, 1, 1, 1], "skill_id": [7, 7, 7, 7], "correct": [1, 0, 1, 1]})
    d = compteurs_causaux(df)
    assert d["succes_avant"].tolist() == [0, 1, 1, 2]
    assert d["echecs_avant"].tolist() == [0, 0, 1, 1]
