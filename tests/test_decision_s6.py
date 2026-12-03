"""Tests de la décision S6 (evaluation/decision_s6.py) sur données SYNTHÉTIQUES (aucune simulation du protocole)."""
import numpy as np
import pandas as pd
import pytest

from pfa08.evaluation.decision_s6 import analyse_principale, contraste_apparie, contrastes, verdict


def c(direct, bas, haut):
    return {"direct": direct, "ic": [bas, haut], "niveau": 0.9833}


def test_contraste_apparie_constant_et_reproductible():
    r = contraste_apparie(np.full(50, -2.0), 500, 0.9833, 42)
    assert r["direct"] == -2.0 and r["ic"] == [-2.0, -2.0]
    d = np.random.default_rng(0).normal(1.0, 1.0, 300)
    assert contraste_apparie(d, 500, 0.95, 42) == contraste_apparie(d, 500, 0.95, 42)


def test_contraste_apparie_niveau_plus_haut_ic_plus_large():
    d = np.random.default_rng(1).normal(0.3, 1.0, 300)
    a, b = contraste_apparie(d, 2000, 0.95, 42)["ic"], contraste_apparie(d, 2000, 0.9833, 42)["ic"]
    assert b[0] <= a[0] and b[1] >= a[1]


@pytest.mark.parametrize("c_fm,c_mr,attendu", [
    (c(-6.0, -7.0, -5.0), c(2.0, 1.0, 3.0), "efficace"),
    (c(-3.0, -4.0, -2.0), c(2.0, 1.0, 3.0), "partiel"),        # baisse de 30 % < 50 % : condition FM non remplie
    (c(-6.0, -7.0, -5.0), c(0.1, -0.2, 0.4), "partiel"),       # MR : IC contient 0
    (c(-0.5, -1.0, 0.1), c(0.1, -0.2, 0.4), "inefficace"),
    (c(-6.0, -7.0, -5.0), c(-1.0, -1.5, -0.5), "nuisible"),    # le nuisible prime sur le partiel
    (c(1.0, 0.5, 1.5), c(2.0, 1.0, 3.0), "nuisible"),
])
def test_verdicts(c_fm, c_mr, attendu):
    assert verdict(10.0, c_fm, c_mr, 0.5)["verdict"] == attendu


def test_verdict_fm_reference_nulle():
    v = verdict(0.0, c(0.0, 0.0, 0.0), c(2.0, 1.0, 3.0), 0.5)
    assert v["reduction_relative_fm"] is None and v["verdict"] == "partiel"


def _simulations(effet_fm: dict[str, float], effet_mr: dict[str, float], n: int = 30) -> pd.DataFrame:
    rng = np.random.default_rng(3)
    lignes = []
    for profil in ("debutant", "lacunaire"):
        for i in range(n):
            base_fm, base_mr = rng.integers(8, 13), rng.integers(0, 3)
            for conf in ("K_ref", "K_a", "K_b", "K_ab"):
                lignes.append({"variante": "simulateur_principal", "pas": 400, "mode": "livre", "politique": "P2",
                               "profil": profil, "apprenant": i, "configuration": conf,
                               "faux_maitrises_fin": max(0.0, base_fm + effet_fm[conf]),
                               "maitrisees_fin": base_mr + effet_mr[conf], "taux_arret_premature": 0.0,
                               "pas_noyau_maitrise": None})
    return pd.DataFrame(lignes)


CFG = {"graine": 42, "reference": "K_ref", "contrastes_principaux": [["K_a", "K_ref"], ["K_b", "K_ref"], ["K_ab", "K_ref"]],
       "simulation": {"politique_principale": "P2", "mode_principal": "livre", "pas_principal": 400},
       "bootstrap": {"tirages": 500, "niveau_ic": 0.9833},
       "criteres": {"reduction_relative_faux_maitrises_min": 0.5,
                    "objectif_demonstrateur": {"faux_maitrises_max": 1.0, "maitrisees_min": 10.0, "arret_premature_max": 0.05}}}


def test_analyse_principale_verdicts_et_veto():
    df = _simulations({"K_ref": 0, "K_a": -8, "K_b": 0, "K_ab": -8}, {"K_ref": 0, "K_a": 3, "K_b": 0, "K_ab": 3})
    veto = {"K_ref": True, "K_a": True, "K_b": True, "K_ab": False}
    r = analyse_principale(df, CFG, veto)
    assert r["verdicts"]["K_a"]["verdict"] == "efficace"
    assert r["verdicts"]["K_b"]["verdict"] == "inefficace"
    assert r["verdicts"]["K_ab"]["verdict"].startswith("efficace mais veto violé")
    assert r["contrastes"]["apprenants"] == 60


def test_appariement_rompu_detecte():
    df = _simulations({k: 0 for k in ("K_ref", "K_a", "K_b", "K_ab")}, {k: 0 for k in ("K_ref", "K_a", "K_b", "K_ab")})
    df = df.drop(index=df[(df.configuration == "K_a")].index[0])
    with pytest.raises(ValueError, match="appariement"):
        contrastes(df, [["K_a", "K_ref"]], 100, 0.95, 42)
