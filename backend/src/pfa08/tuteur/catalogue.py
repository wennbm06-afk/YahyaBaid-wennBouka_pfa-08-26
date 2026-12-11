"""Vues publiques du référentiel et des exercices : ce que l'interface apprenant a le droit de voir.

Rôle : construire, à partir des données internes (YAML), les informations renvoyées au frontend par
GET /competences et GET /exercices. Les exercices sont filtrés par LISTE BLANCHE : seuls les champs de
CHAMPS_PUBLICS_EXERCICE sortent ; les tests et la solution, qui permettraient de tricher, ne sortent jamais,
même si un champ est ajouté plus tard au YAML.
Jalon : construction de l'application, étape 3 (journal du 11/12/2026).
"""
from __future__ import annotations

from typing import Any

from pfa08.domain_model.graph import Referentiel, prerequis_bloquants

# Champs d'un exercice montrés à l'apprenant. Exclus volontairement : tests, solution (secrets),
# aides (niveaux d'aide du futur assistant RAG, S7-S8) et statut (relecture par l'encadrant).
CHAMPS_PUBLICS_EXERCICE: tuple[str, ...] = ("id", "competence", "prerequis_mobilises", "difficulte", "type", "enonce")


def vue_publique_exercice(exercice: dict[str, Any]) -> dict[str, Any]:
    """Renvoie une copie de l'exercice réduite aux champs publics (liste blanche).

    Paramètre : exercice tel que lu dans domain_model/exercises/*.yaml.
    Renvoie : dictionnaire sans tests ni solution ; un champ public absent du YAML est omis.
    """
    return {champ: exercice[champ] for champ in CHAMPS_PUBLICS_EXERCICE if champ in exercice}


def referentiel_public(referentiel: Referentiel, mode_graphe: str, seuil_maitrise: float,
                       maitrise_initiale: float) -> dict[str, Any]:
    """Décrit les compétences et leurs prérequis pour l'affichage de la progression.

    Paramètres :
        referentiel : compétences et graphe chargés depuis domain_model/.
        mode_graphe : "livre" (seuls les arcs obligatoires validés bloquent) ou "strict" (tous les obligatoires),
            comme pour la recommandation (configs/recommandation.yaml).
        seuil_maitrise : seuil au-delà duquel une compétence est déclarée maîtrisée (0,95, K_ref).
        maitrise_initiale : L0, maîtrise supposée d'une compétence jamais travaillée.
    Renvoie : {"seuil_maitrise", "maitrise_initiale", "competences": [...]}, compétences dans l'ordre du
        référentiel, chacune avec ses prérequis (source, type, statut, bloquant).
    """
    competences = []
    for cid, c in referentiel.competences.items():
        # Même règle que le recommandeur (politiques.py) : tout mode autre que "strict" se lit comme "livre".
        bloquants = prerequis_bloquants(referentiel, cid, seulement_valides=(mode_graphe != "strict"))
        prerequis = [{"source": a["source"], "type": a["type"], "statut": a["statut"], "bloquant": a["source"] in bloquants}
                     for a in referentiel.arcs if a["cible"] == cid]
        competences.append({"id": cid, "nom": c["nom"], "niveau": c["niveau"], "noyau": bool(c.get("noyau")),
                            "description": c.get("description", ""), "prerequis": prerequis})
    return {"seuil_maitrise": seuil_maitrise, "maitrise_initiale": maitrise_initiale, "competences": competences}
