"""Tests du vérificateur des scénarios S6 (recommendation/scenarios_s6.py) sur scénarios SYNTHÉTIQUES.

Les scénarios scellés SC01-SC10 ne sont pas lus ici : ils ne sont évalués qu'une fois, par scripts/evaluer_s6.py.
"""
from pathlib import Path

import yaml

from pfa08.domain_model.graph import charger_referentiel
from pfa08.knowledge_tracing.bkt import ParametresBKT
from pfa08.knowledge_tracing.configurations import ConfigurationSuivi
from pfa08.knowledge_tracing.regle_maitrise import PreuveDifficile, RegleMaitrise
from pfa08.recommendation.politiques import Exercice, Recommandation, Recommandeur, banque_controle
from pfa08.recommendation.scenarios_s6 import (contexte_s6, ecarts_au_connu, evaluer_suivi, historique_synthetique,
                                               verifier_s6)

RACINE = Path(__file__).resolve().parents[1]
REF = charger_referentiel(RACINE / "domain_model")
CFG = yaml.safe_load((RACINE / "configs/recommandation.yaml").read_text(encoding="utf-8"))
BANQUE = banque_controle(yaml.safe_load((RACINE / "domain_model/exercises/banque_controle.yaml").read_text(encoding="utf-8")))
P = ParametresBKT(0.3, 0.2, 0.2, 0.1)
SANS = ConfigurationSuivi("X", P, RegleMaitrise(0.95))
AVEC = ConfigurationSuivi("Y", P, RegleMaitrise(0.95, PreuveDifficile(2, 1)))
META = Recommandeur(REF, BANQUE, CFG).metadonnees


def test_historique_synthetique():
    assert historique_synthetique("C03", [[1, True], [3, False]]) == [("SYN-C03-1", True), ("SYN-C03-3", False)]


def test_suivi_statut_et_regle():
    scn = {"competence": "C03", "reponses": [[1, True]] * 12, "attendu": {"maitrisee": True}}
    a, b = evaluer_suivi(scn, SANS, META), evaluer_suivi(scn, AVEC, META)
    assert a["maitrise"] == b["maitrise"] > 0.95            # la règle ne change pas la probabilité
    assert a["satisfait"] and not b["satisfait"]            # mais elle change la décision (aucune réussite >= 2)


def test_suivi_maitrise_max():
    scn = {"competence": "C03", "reponses": [[2, False]], "attendu": {"maitrise_max": 0.5}}
    assert evaluer_suivi(scn, SANS, META)["satisfait"]


def test_contexte_preuves_prefixees():
    scn = {"mode_graphe": "livre", "maitrise": {"base": 0.2, "C02": 0.97, "C01": 0.97}, "preuves": "toutes",
           "historique": [{"exercice": "SYN-C05-1", "correct": False}]}
    ctx = contexte_s6(scn, REF, 0.95)
    assert ctx.historique == [("SYN-C01-2", True), ("SYN-C02-2", True), ("SYN-C05-1", False)]
    assert ctx.maitrise["C02"] == 0.97 and ctx.maitrise["C20"] == 0.2


def _rec(c, d, **just):
    return Recommandation("ok", "P2", Exercice(f"SYN-{c}-{d}", c, d), 0.5,
                          {"maitrise": 0.1, "prerequis": [], "difficulte": d, **just})


def test_verifier_g2_suit_la_regle():
    scn = {"mode_graphe": "livre", "maitrise": {"base": 0.2, "C04": 0.97}, "preuves": [], "attendu": {}}
    ctx = contexte_s6(scn, REF, 0.95)
    rec = _rec("C04", 3)
    assert "G2" in verifier_s6(rec, ctx, scn, REF, Recommandeur(REF, BANQUE, CFG))           # S5 : C04 maîtrisée
    assert "G2" not in verifier_s6(rec, ctx, scn, REF, Recommandeur(REF, BANQUE, CFG, AVEC.regle))   # (a) : non


def test_verifier_attentes_et_g5():
    scn = {"mode_graphe": "livre", "maitrise": {"base": 0.2}, "preuves": [],
           "attendu": {"competence_hors": ["C06"], "si_competence": {"C06": {"difficulte_min": 2}}}}
    ctx = contexte_s6(scn, REF, 0.95)
    ko = verifier_s6(_rec("C06", 3), ctx, scn, REF, Recommandeur(REF, BANQUE, CFG))
    assert "attendu:competence_hors" in ko and "G5" in ko and "attendu:si_competence" not in ko
    ko = verifier_s6(_rec("C06", 1), ctx, scn, REF, Recommandeur(REF, BANQUE, CFG))
    assert "attendu:si_competence" in ko


def test_ecarts_au_connu():
    scn = {"suivi": [{"id": "Z1", "connu_avant_scellement": {"X": "satisfait"}}], "recommandation": []}
    assert ecarts_au_connu([{"scenario": "Z1", "configuration": "X", "politique": "-", "satisfait": True}], scn) == []
    assert len(ecarts_au_connu([{"scenario": "Z1", "configuration": "X", "politique": "-", "satisfait": False}], scn)) == 1
    assert ecarts_au_connu([{"scenario": "Z1", "configuration": "Y", "politique": "-", "satisfait": False}], scn) == []
