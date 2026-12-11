"""Tests du référentiel et du graphe de prérequis (R1, R2)."""
from pathlib import Path

from pfa08.domain_model.graph import (
    charger_referentiel, competences_accessibles, prerequis_bloquants, verifier_referentiel,
)

RACINE = Path(__file__).resolve().parents[1]
REF = charger_referentiel(RACINE / "domain_model")


def test_vingt_competences_et_fiches_completes():
    assert len(REF.competences) == 20
    for cid, c in REF.competences.items():
        for champ in ("nom", "niveau", "description", "objectifs", "ressources", "noyau"):
            assert champ in c, f"{cid} : champ {champ} manquant"
        assert len(c["objectifs"]) >= 1


def test_referentiel_conforme():
    assert verifier_referentiel(REF) == []


def test_noyau_quinze_competences():
    assert len(REF.noyau) == 15


def test_aucun_arc_non_valide_ne_bloque():
    # Tant que l'encadrant n'a validé aucun arc, aucune compétence n'est bloquée.
    for c in REF.competences:
        assert prerequis_bloquants(REF, c, seulement_valides=True) == {
            s for s, _, d in REF.graphe.in_edges(c, data=True)
            if d["type"] == "obligatoire" and d["statut"] == "valide"
        }


def test_etat_livre_aucun_blocage():
    # ÉTAT LIVRÉ (seulement_valides=True) : aucun arc n'est encore validé par l'encadrant,
    # donc toutes les compétences sont accessibles, même pour un débutant.
    acc = competences_accessibles(REF, set(), seulement_valides=True)
    assert acc == set(REF.competences)


# Les trois scénarios suivants sont en MODE STRICT (seulement_valides=False) : ils simulent la
# situation où l'encadrant aurait validé TOUS les arcs obligatoires proposés. Ils testent la logique
# du moteur d'accès, pas l'état actuel du graphe livré.

def test_scenario_strict_debutant():
    # Profil 1 : débutant, rien de maîtrisé -> C01 accessible, C12 non
    acc = competences_accessibles(REF, set(), seulement_valides=False)
    assert "C01" in acc and "C12" not in acc


def test_scenario_strict_arc_recommande_ne_bloque_pas():
    # Profil 2 : maîtrise C01, C02 mais pas C07 -> C08 (chaînes) et C09 (listes) restent accessibles,
    # car C07 -> C08 et C07 -> C09 sont "recommandee" depuis la révision S2.
    acc = competences_accessibles(REF, {"C01", "C02"}, seulement_valides=False)
    assert "C08" in acc and "C09" in acc


def test_scenario_strict_intermediaire():
    # Profil 3 : maîtrise C01-C05 -> C12 accessible ; C13 bloquée par C12
    acc = competences_accessibles(REF, {"C01", "C02", "C03", "C04", "C05"}, seulement_valides=False)
    assert "C12" in acc and "C13" not in acc


def test_detection_cycle():
    import copy
    import networkx as nx
    ref2 = copy.deepcopy(REF)
    ref2.arcs.append({"source": "C20", "cible": "C01", "type": "obligatoire", "statut": "propose", "justification": "x"})
    ref2.graphe.add_edge("C20", "C01", type="obligatoire", statut="propose")
    assert any("cycle" in e for e in verifier_referentiel(ref2))
    assert not nx.is_directed_acyclic_graph(ref2.graphe)
