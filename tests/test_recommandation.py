"""Tests des politiques de recommandation, des scénarios et du simulateur (S5)."""
import random
from pathlib import Path

import numpy as np
import pytest
import yaml

from pfa08.domain_model.graph import charger_referentiel
from pfa08.knowledge_tracing.bkt import ParametresBKT, trace_sequence
from pfa08.knowledge_tracing.etat import mettre_a_jour
from pfa08.recommendation.politiques import Contexte, Recommandeur, banque_controle
from pfa08.recommendation.scenarios import contexte, verifier
from pfa08.recommendation.simulation import profil_initial, simuler, simuler_oracle

RACINE = Path(__file__).resolve().parents[1]
REF = charger_referentiel(RACINE / "domain_model")
CFG = yaml.safe_load((RACINE / "configs/recommandation.yaml").read_text(encoding="utf-8"))
SCN = yaml.safe_load((RACINE / "domain_model/scenarios_recommandation.yaml").read_text(encoding="utf-8"))
BANQUE = banque_controle(yaml.safe_load((RACINE / "domain_model/exercises/banque_controle.yaml").read_text(encoding="utf-8")))
REC = Recommandeur(REF, BANQUE, CFG)


def ctx(base=0.2, mode="livre", **m):
    d = {c: base for c in REF.competences}
    d.update(m)
    return Contexte(d, [], mode)


def test_banque_controle_couvre_le_noyau():
    assert {e.competence for e in BANQUE} == REF.noyau and len(BANQUE) == 45


def test_jamais_hors_noyau_ni_maitrise():
    c = ctx(base=0.97, C10=0.1, C14=0.1, C11=0.4)
    assert REC.competences_candidates(c) == ["C11"]


def test_mode_strict_bloque_mode_livre_non():
    assert REC.competences_candidates(ctx(mode="strict")) == ["C01"]
    assert len(REC.competences_candidates(ctx(mode="livre"))) == 15      # aucun arc validé : rien ne bloque


def test_dernier_exercice_jamais_repropose():
    c = ctx(mode="strict")
    c.historique = [("SYN-C01-1", False)]
    for pol in ("R0", "R1", "R2"):
        for g in range(20):
            assert REC.recommander(c, pol, random.Random(g)).exercice.id != "SYN-C01-1"


def test_noyau_maitrise_statut_termine():
    for pol in ("R0", "R1", "R2"):
        assert REC.recommander(ctx(base=0.97), pol).statut == "termine"


def test_justification_complete():
    r = REC.recommander(ctx(mode="strict", C01=0.97, C02=0.97, C03=0.97, C04=0.97, C05=0.97), "R2")
    j = r.justification
    assert {"competence", "maitrise", "prerequis", "difficulte_cible", "besoin", "preparation", "diversite", "score"} <= set(j)
    assert j["score"] == pytest.approx(j["besoin"] * j["preparation"] * j["diversite"], abs=1e-3)


def test_r0_reproductible_a_graine_fixe():
    a = [REC.recommander(ctx(), "R0", random.Random(5)).exercice.id for _ in range(3)]
    assert len(set(a)) == 1


@pytest.mark.parametrize("politique,attendu", [("R2", 10), ("R1", 8)])
def test_conformite_aux_scenarios(politique, attendu):
    ok = sum(not verifier(REC.recommander(contexte(s, REF), politique), contexte(s, REF), s, REF, SCN["seuil_maitrise"])
             for s in SCN["scenarios"])
    assert ok == attendu


def test_mise_a_jour_pas_a_pas_identique_a_bkt():
    p = ParametresBKT(0.3, 0.1, 0.2, 0.1)
    ref = trace_sequence(np.array([1, 0, 1]), p)
    L = p.L0
    for t, c in enumerate([1, 0, 1]):
        u = mettre_a_jour(L, bool(c), p)
        assert u.p_predite == pytest.approx(ref["p"][t]) and u.l_posterior == pytest.approx(ref["posterior"][t])
        L = u.l_prior_suivant


def test_simulateur_valide_par_l_oracle():
    theta0 = profil_initial("debutant", REF, random.Random(0))
    r = simuler_oracle(REF, theta0, 400, 0)
    assert r.maitrisees_fin == 15 and r.pas_noyau_maitrise is not None


def test_simulation_appariee_et_deterministe():
    theta0 = profil_initial("lacunaire", REF, random.Random(3))
    bkt = ParametresBKT(**CFG["bkt_apriori"])
    a = simuler(REC, REF, theta0, "R2", "livre", 50, 3, bkt)
    b = simuler(REC, REF, theta0, "R2", "livre", 50, 3, bkt)
    assert a == b
