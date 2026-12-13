"""Tests de tuteur/catalogue.py : vues publiques des exercices (sans secrets) et du référentiel (étape 3)."""

from pfa08.chemins import RACINE_BACKEND
from pfa08.tuteur.banque import charger_banque_demonstrateur
from pfa08.domain_model.graph import charger_referentiel, prerequis_bloquants
from pfa08.tuteur.catalogue import CHAMPS_PUBLICS_EXERCICE, referentiel_public, vue_publique_exercice

BANQUE = charger_banque_demonstrateur()  # toute la banque (v0 + v1, 13/12/2026) : aucune solution ne doit fuiter
REF = charger_referentiel(RACINE_BACKEND / "domain_model")


def test_vue_publique_sans_tests_ni_solution():
    for e in BANQUE:
        v = vue_publique_exercice(e)
        assert "tests" not in v and "solution" not in v
        assert set(v) <= set(CHAMPS_PUBLICS_EXERCICE)
        assert v["enonce"] == e["enonce"] and v["difficulte"] == e["difficulte"]


def test_liste_blanche_un_nouveau_champ_ne_fuit_pas():
    # Un champ ajouté plus tard au YAML (ici « indice_secret ») n'est pas publié tant qu'il n'est pas listé.
    e = dict(BANQUE[0], indice_secret="réponse : 42")
    assert "indice_secret" not in vue_publique_exercice(e)


def test_referentiel_public_complet_et_ordonne():
    r = referentiel_public(REF, "livre", 0.95, 0.2)
    assert (r["seuil_maitrise"], r["maitrise_initiale"]) == (0.95, 0.2)
    assert [c["id"] for c in r["competences"]] == list(REF.competences)
    assert sum(c["noyau"] for c in r["competences"]) == 15
    assert sum(len(c["prerequis"]) for c in r["competences"]) == len(REF.arcs)


def test_aucun_prerequis_bloquant_en_etat_livre():
    # Aucun arc n'est encore validé par l'encadrant : en mode livré, rien ne bloque (règle R2 de l'expertise).
    r = referentiel_public(REF, "livre", 0.95, 0.2)
    assert not any(p["bloquant"] for c in r["competences"] for p in c["prerequis"])


def test_mode_strict_marque_les_obligatoires_comme_le_graphe():
    r = referentiel_public(REF, "strict", 0.95, 0.2)
    for c in r["competences"]:
        attendus = prerequis_bloquants(REF, c["id"], seulement_valides=False)
        assert {p["source"] for p in c["prerequis"] if p["bloquant"]} == attendus
