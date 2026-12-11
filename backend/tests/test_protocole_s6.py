"""Garde-fous du protocole scellé S6 (docs/protocole_s6.md, configs/evaluation_s6.yaml, domain_model/scenarios_s6.yaml).

Ces tests vérifient la COHÉRENCE des fichiers scellés : graines et identifiants nouveaux, flux aléatoires disjoints,
configurations complètes, chiffres du tableau §3.2 (critères C1-C3 qui fixent le correctif (b)).
Ils n'évaluent aucune configuration sur les scénarios S6 : cette évaluation est faite une seule fois, à l'étape 4
du protocole.
"""

import pytest
import yaml

from pfa08.chemins import RACINE_BACKEND
from pfa08.knowledge_tracing.bkt import ParametresBKT
from pfa08.knowledge_tracing.etat import mettre_a_jour

CFG = yaml.safe_load((RACINE_BACKEND / "configs/evaluation_s6.yaml").read_text(encoding="utf-8"))
SCN = yaml.safe_load((RACINE_BACKEND / "domain_model/scenarios_s6.yaml").read_text(encoding="utf-8"))
SCN_S5 = yaml.safe_load((RACINE_BACKEND / "domain_model/scenarios_recommandation.yaml").read_text(encoding="utf-8"))
CFG_S5 = yaml.safe_load((RACINE_BACKEND / "configs/recommandation.yaml").read_text(encoding="utf-8"))
SIM = CFG["simulation"]


def graines_s6() -> set[int]:
    """Tous les flux utilisés en S6 : g (theta0), g + 1 (réponses), g + 2 (politique), pour chaque apprenant."""
    g = SIM["graines"]
    return {g["base"] + g["pas_profil"] * k + g["espacement"] * i + d
            for k in range(len(SIM["profils"])) for i in range(SIM["apprenants_par_profil"]) for d in range(3)}


def test_graines_disjointes_de_s5_et_sans_reutilisation_de_flux():
    s6 = graines_s6()
    # S5 : graine = 1000 x profil + i, flux graine et graine + 1 (scripts/run_simulation.py)
    s5 = {1000 * k + i + d for k in range(3) for i in range(100) for d in range(2)}
    assert not s6 & s5
    # 3 flux par apprenant, tous distincts : aucun flux n'est partagé entre deux rôles ou deux apprenants
    assert len(s6) == 3 * len(SIM["profils"]) * SIM["apprenants_par_profil"]


def test_identifiants_nouveaux_et_motives():
    ids = [s["id"] for s in SCN["suivi"] + SCN["recommandation"]]
    assert len(ids) == len(set(ids)) == 10
    assert not set(ids) & {s["id"] for s in SCN_S5["scenarios"]}
    assert all(s.get("motif") for s in SCN["suivi"] + SCN["recommandation"])
    # G1-G6 reprennent exactement P1-P6 de S5
    assert list(SCN["proprietes_globales"].values()) == list(SCN_S5["proprietes_globales"].values())


def test_resultats_connus_bien_formes():
    configs = set(CFG["configurations"])
    for s in SCN["suivi"] + SCN["recommandation"]:
        connu = s["connu_avant_scellement"]
        assert set(connu) <= configs and set(connu.values()) <= {"satisfait", "echoue"}
    # SC05 est le seul scénario de suivi entièrement inconnu au scellement (protocole §2)
    assert [s["id"] for s in SCN["suivi"] if not s["connu_avant_scellement"]] == ["SC05"]


def test_configurations_completes_et_reference_identique_a_s5():
    assert set(CFG["configurations"]) == {"K_ref", "K_a", "K_b", "K_ab"}
    assert CFG["configurations"]["K_ref"]["apriori"] == CFG_S5["bkt_apriori"]
    assert CFG["seuil_maitrise"] == CFG_S5["seuil_maitrise"] == SCN["seuil_maitrise"]
    assert CFG["bootstrap"]["niveau_ic"] == pytest.approx(1 - 0.05 / len(CFG["contrastes_principaux"]), abs=1e-4)


def _prior_apres(p: ParametresBKT, reponses: list[bool]) -> float:
    """Prior (avant la réponse suivante) après une suite de réponses depuis L0."""
    L = p.L0
    for c in reponses:
        L = mettre_a_jour(L, c, p).l_prior_suivant
    return L


def _reussites_pour(p: ParametresBKT, seuil: float) -> int:
    """Nombre de réussites consécutives depuis L0 pour que le prior atteigne le seuil."""
    n, L = 0, p.L0
    while L < seuil:
        L, n = mettre_a_jour(L, True, p).l_prior_suivant, n + 1
    return n


@pytest.mark.parametrize("valeurs,prior1,n,alternance", [
    ((0.2, 0.15, 0.15, 0.1), 0.66, 3, 0.971),     # S5
    ((0.1, 0.1, 0.3, 0.1), 0.325, 4, 0.751),
    ((0.1, 0.05, 0.3, 0.1), 0.2875, 5, 0.576),     # retenue
    ((0.1, 0.1, 0.25, 0.1), 0.357, 4, 0.816),
    ((0.15, 0.1, 0.3, 0.1), 0.412, 4, 0.763),
    ((0.1, 0.08, 0.3, 0.15), 0.300, 5, 0.726),
])
def test_tableau_3_2_du_protocole(valeurs, prior1, n, alternance):
    p = ParametresBKT(*valeurs)
    assert _prior_apres(p, [True]) == pytest.approx(prior1, abs=5e-4)
    assert _reussites_pour(p, CFG["seuil_maitrise"]) == n
    assert _prior_apres(p, [True, False, True, False, True, True]) == pytest.approx(alternance, abs=5e-4)


def test_apriori_prudents_respectent_c1_a_c3():
    a = CFG["apriori_prudents"]
    p = ParametresBKT(**a)
    assert _prior_apres(p, [True]) <= 0.35                              # C1
    assert 5 <= _reussites_pour(p, CFG["seuil_maitrise"]) <= 6          # C2
    assert a["G"] <= 0.3 and a["S"] <= 0.1 and 1 - a["S"] > a["G"]      # C3
