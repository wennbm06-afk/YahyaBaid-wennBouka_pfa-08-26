"""Revue des arcs du graphe de prérequis par l'encadrant (R8) : application de ses décisions et contrôles.

Rôle : lire la grille docs/grille_relecture_arcs_r8.csv, appliquer à une COPIE en mémoire du référentiel les
décisions que l'encadrant y aura inscrites, puis vérifier que le graphe obtenu reste utilisable :
  1. il est acyclique ;
  2. chaque compétence du noyau est accessible : en partant de rien et en maîtrisant pas à pas ce qui est
     débloqué, on finit par atteindre tout le noyau ;
  3. chaque chemin est réalisable avec les exercices disponibles : une compétence ne compte comme atteinte
     que si la banque contient au moins un exercice pour elle.
Le 4e contrôle (repli quand aucun exercice n'est accessible) porte sur le recommandeur : il est dans
tests/test_revue_r8.py.

Ce module ne décide rien et n'écrit rien : prerequis.yaml n'est modifié qu'à la main, après décision, et le
démonstrateur ne lit pas la grille. Une décision appliquée donne à l'arc le statut « valide » : c'est ce statut
qui permet à un arc obligatoire de bloquer dans l'état livré (règle R2, domain_model/prerequis.yaml).
Jalon : S8, étape A2 (docs/suivi_s8.md ; expertise S7, Q5 : « pas de décision sans dossier par arc »).
"""
from __future__ import annotations

import csv
from pathlib import Path

import networkx as nx

from pfa08.domain_model.graph import Referentiel, prerequis_bloquants

# Valeurs admises dans la colonne decision_encadrant, et type d'arc qui en résulte (None : arc retiré).
# Les deux graphies de « recommandé » sont admises : la grille est remplie à la main.
DECISIONS: dict[str, str | None] = {
    "obligatoire": "obligatoire",
    "recommandé": "recommandee",
    "recommandee": "recommandee",
    "approfondissement": "approfondissement",
    "rejet": None,
}
# Statut donné à un arc sur lequel l'encadrant s'est prononcé.
STATUT_DECIDE = "valide"


class DecisionInvalide(ValueError):
    """Valeur hors vocabulaire dans la grille, ou décision portant sur un arc absent du graphe."""


def lire_decisions(chemin: str | Path) -> dict[tuple[str, str], str]:
    """Décisions inscrites dans la grille R8, par arc (source, cible).

    Une ligne dont la colonne decision_encadrant est vide est ignorée (arc non encore examiné).
    Lève DecisionInvalide si une valeur n'appartient pas à DECISIONS.
    """
    decisions: dict[tuple[str, str], str] = {}
    with open(chemin, encoding="utf-8", newline="") as f:
        for ligne in csv.DictReader(f):
            valeur = ligne["decision_encadrant"].strip().lower()
            if not valeur:
                continue
            if valeur not in DECISIONS:
                raise DecisionInvalide(f"décision « {valeur} » pour {ligne['arc']} (attendu : {', '.join(DECISIONS)})")
            source, cible = (x.strip() for x in ligne["arc"].split("->"))
            decisions[(source, cible)] = valeur
    return decisions


def appliquer_decisions(ref: Referentiel, decisions: dict[tuple[str, str], str]) -> Referentiel:
    """Copie du référentiel où chaque arc décidé change de type (statut « valide ») ou disparaît (« rejet »).

    Le référentiel reçu n'est pas modifié. Lève DecisionInvalide si une décision vise un arc inexistant.
    """
    existants = {(a["source"], a["cible"]) for a in ref.arcs}
    inconnus = sorted(set(decisions) - existants)
    if inconnus:
        raise DecisionInvalide(f"décision sur un arc absent du graphe : {inconnus}")
    arcs: list[dict] = []
    for a in ref.arcs:
        cle = (a["source"], a["cible"])
        if cle not in decisions:
            arcs.append(dict(a))
            continue
        nouveau_type = DECISIONS[decisions[cle]]
        if nouveau_type is not None:
            arcs.append({**a, "type": nouveau_type, "statut": STATUT_DECIDE})
    graphe = nx.DiGraph()
    graphe.add_nodes_from(ref.competences)
    for a in arcs:
        graphe.add_edge(a["source"], a["cible"], type=a["type"], statut=a["statut"])
    return Referentiel(dict(ref.competences), arcs, graphe)


def progression(ref: Referentiel, competences_avec_exercice: set[str] | None, seulement_valides: bool) -> set[str]:
    """Compétences du noyau atteintes en partant de rien.

    À chaque tour, une compétence du noyau est atteinte si tous ses prérequis bloquants (selon le mode) le sont
    déjà et, quand competences_avec_exercice est donné, si elle a au moins un exercice. On s'arrête quand plus
    rien ne change. competences_avec_exercice = None : accessibilité par le graphe seul.
    """
    atteintes: set[str] = set()
    while True:
        nouvelles = {
            c for c in ref.noyau - atteintes
            if prerequis_bloquants(ref, c, seulement_valides) <= atteintes
            and (competences_avec_exercice is None or c in competences_avec_exercice)
        }
        if not nouvelles:
            return atteintes
        atteintes |= nouvelles


def controler_graphe(ref: Referentiel, competences_avec_exercice: set[str], seulement_valides: bool) -> list[str]:
    """Anomalies du graphe pour les contrôles 1 à 3 (liste vide : graphe utilisable).

    seulement_valides=True : état livré (seuls les arcs obligatoires validés bloquent) ;
    seulement_valides=False : mode strict (tous les arcs obligatoires bloquent).
    """
    anomalies: list[str] = []
    if not nx.is_directed_acyclic_graph(ref.graphe):
        anomalies.append(f"cycle : {nx.find_cycle(ref.graphe)}")
        return anomalies          # les contrôles suivants supposent un graphe sans cycle
    accessibles = progression(ref, None, seulement_valides)
    for c in sorted(ref.noyau - accessibles):
        anomalies.append(f"{c} inaccessible par le graphe (prérequis bloquants : "
                         f"{sorted(prerequis_bloquants(ref, c, seulement_valides))})")
    realisables = progression(ref, competences_avec_exercice, seulement_valides)
    for c in sorted(accessibles - realisables):
        raison = "aucun exercice" if c not in competences_avec_exercice else "un prérequis bloquant n'a pas d'exercice"
        anomalies.append(f"{c} accessible mais non réalisable ({raison})")
    return anomalies
