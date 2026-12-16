"""Tests de la revue R8 des arcs (S8, étape A2) : à relancer après chaque décision de l'encadrant.

Les décisions inscrites dans docs/grille_relecture_arcs_r8.csv sont appliquées à une copie du graphe
(pfa08/domain_model/revue_r8.py) ; on vérifie, dans l'état livré et en mode strict :
  1. graphe acyclique ;   2. chaque compétence du noyau accessible ;
  3. chaque chemin réalisable avec les exercices de la banque du démonstrateur ;
  4. repli défini quand aucun exercice n'est accessible (statut « aucun_candidat », sans erreur).
Aujourd'hui la grille ne contient aucune décision : le graphe appliqué est le graphe livré.
Commande : cd backend && python -m pytest -q tests/test_revue_r8.py
"""
import csv
import typing

import pytest
import yaml

from pfa08.api.contrats import Recommandation as RecommandationApi
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET
from pfa08.domain_model.graph import charger_referentiel, prerequis_bloquants
from pfa08.domain_model.revue_r8 import (
    DecisionInvalide, appliquer_decisions, controler_graphe, lire_decisions, progression,
)
from pfa08.recommendation.politiques import POLITIQUES, Contexte, Exercice, Recommandeur
from pfa08.tuteur.banque import charger_banque_demonstrateur

GRILLE = RACINE_PROJET / "docs/grille_relecture_arcs_r8.csv"
REF = charger_referentiel(RACINE_BACKEND / "domain_model")
BANQUE = charger_banque_demonstrateur()
AVEC_EXERCICE = {e["competence"] for e in BANQUE}
CFG = yaml.safe_load((RACINE_BACKEND / "configs/recommandation.yaml").read_text(encoding="utf-8"))
MODES = {"livré": True, "strict": False}     # valeur : seulement_valides


def graphe_apres_decisions():
    return appliquer_decisions(REF, lire_decisions(GRILLE))


# ---------- la grille
def test_grille_couvre_exactement_les_arcs_du_graphe():
    with open(GRILLE, encoding="utf-8", newline="") as f:
        lignes = list(csv.DictReader(f))
    assert len(lignes) == 32
    attendu = {(f"{a['source']} -> {a['cible']}", a["type"]) for a in REF.arcs}
    assert {(x["arc"], x["type_actuel"]) for x in lignes} == attendu


def test_decisions_de_la_grille_lisibles():
    # Échoue si l'encadrant a écrit une valeur hors vocabulaire : à corriger avant de reporter la décision.
    lire_decisions(GRILLE)


# ---------- contrôles 1 à 3, sur le graphe livré et sur le graphe après décisions
@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("variante", ["livré", "après décisions"])
def test_graphe_acyclique_noyau_accessible_chemins_realisables(variante, mode):
    ref = REF if variante == "livré" else graphe_apres_decisions()
    assert controler_graphe(ref, AVEC_EXERCICE, seulement_valides=MODES[mode]) == []


# ---------- comportement de l'application des décisions (décisions fictives)
def test_rejet_retire_l_arc_sans_toucher_au_referentiel_d_origine():
    ref = appliquer_decisions(REF, {("C05", "C12"): "rejet"})
    assert not ref.graphe.has_edge("C05", "C12")
    assert REF.graphe.has_edge("C05", "C12") and len(ref.arcs) == len(REF.arcs) - 1


def test_obligatoire_decide_bloque_dans_l_etat_livre():
    ref = appliquer_decisions(REF, {("C02", "C04"): "obligatoire"})
    assert prerequis_bloquants(ref, "C04", seulement_valides=True) == {"C02"}
    assert prerequis_bloquants(REF, "C04", seulement_valides=True) == set()


def test_recommande_decide_ne_bloque_pas():
    ref = appliquer_decisions(REF, {("C01", "C02"): "recommandé"})
    assert ref.graphe.edges["C01", "C02"] == {"type": "recommandee", "statut": "valide"}
    assert prerequis_bloquants(ref, "C02", seulement_valides=False) == set()


def test_valeur_hors_vocabulaire_refusee(tmp_path):
    grille = tmp_path / "grille.csv"
    grille.write_text("arc,decision_encadrant\nC01 -> C02,peut-être\n", encoding="utf-8")
    with pytest.raises(DecisionInvalide):
        lire_decisions(grille)


def test_decision_sur_un_arc_inexistant_refusee():
    with pytest.raises(DecisionInvalide):
        appliquer_decisions(REF, {("C20", "C01"): "obligatoire"})


# ---------- les contrôles détectent bien les défauts (sinon un test vert ne prouverait rien)
def test_controle_detecte_une_competence_sans_exercice():
    sans_c01 = AVEC_EXERCICE - {"C01"}
    anomalies = controler_graphe(REF, sans_c01, seulement_valides=False)
    assert any(a.startswith("C01 accessible mais non réalisable (aucun exercice)") for a in anomalies)
    # En mode strict, tout le noyau dépend de C01 : plus rien n'est réalisable.
    assert progression(REF, sans_c01, seulement_valides=False) == set()


def test_controle_detecte_un_noyau_inaccessible():
    ref = appliquer_decisions(REF, {})
    ref.graphe.add_edge("C18", "C19", type="obligatoire", statut="valide")   # C18 est hors noyau
    anomalies = controler_graphe(ref, AVEC_EXERCICE, seulement_valides=True)
    assert any(a.startswith("C19 inaccessible") for a in anomalies)


def test_controle_detecte_un_cycle():
    ref = appliquer_decisions(REF, {})
    ref.graphe.add_edge("C20", "C01", type="recommandee", statut="propose")
    assert controler_graphe(ref, AVEC_EXERCICE, seulement_valides=True)[0].startswith("cycle")


# ---------- contrôle 4 : repli quand aucun exercice n'est accessible
@pytest.mark.parametrize("politique", POLITIQUES)
def test_repli_aucun_candidat_quand_aucun_exercice_accessible(politique):
    # Mode strict, débutant : seule C01 est accessible ; on retire ses exercices de la banque.
    banque = [Exercice(e["id"], e["competence"], e["difficulte"]) for e in BANQUE if e["competence"] != "C01"]
    rec = Recommandeur(REF, banque, CFG)
    ctx = Contexte({c: 0.0 for c in REF.competences}, [], "strict")
    r = rec.recommander(ctx, politique)
    assert (r.statut, r.exercice) == ("aucun_candidat", None)


def test_repli_prevu_par_le_contrat_de_l_api():
    statuts = typing.get_args(RecommandationApi.model_fields["statut"].annotation)
    assert "aucun_candidat" in statuts
