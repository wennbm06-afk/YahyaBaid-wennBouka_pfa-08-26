"""Objectif choisi par l'apprenant : recommandation sur la compétence choisie et prérequis proposés.

Décision du binôme (journal du 13/12/2026) : l'apprenant choisit ce qu'il veut travailler ; le tuteur lui
recommande un exercice de cette compétence (difficulté adaptée à sa maîtrise) et lui PROPOSE, sans l'imposer,
de consolider d'abord les prérequis encore fragiles du chemin qui y mène.

Aucune logique de recommandation n'est réécrite : le module réutilise le Recommandeur de S5 (politiques.py,
non modifié) de deux façons.
  1. Exercice de l'objectif : la politique demandée (P2 par défaut) appliquée à une banque réduite aux
     exercices de l'objectif ; le score et la justification sont donc exactement ceux de P2 pour l'objectif.
  2. Prérequis proposés : pour chaque compétence du chemin non maîtrisée, le score P2
         score(c) = (1 − m(c)) × préparation(c) × diversité(c)
     calculé par les méthodes du Recommandeur, et l'exercice choisi par Recommandeur.choisir_exercice
     (difficulté visée selon la maîtrise, dernier exercice fait exclu). Les plus hauts scores d'abord :
     les bases les plus utiles et les plus accessibles sont proposées en premier.
Jalon : objectif choisi par l'apprenant (journal du 13/12/2026).
S8, C2 (18/12/2026) : l'ordre des prérequis proposés est délégué à tuteur/ordre_prerequis.py (trois ordres
versionnés) ; l'ordre par défaut, p2_historique, est exactement celui d'avant.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from pfa08.domain_model.graph import Referentiel
from pfa08.recommendation.politiques import Contexte, Exercice, Recommandation, Recommandeur
from pfa08.tuteur.ordre_prerequis import ordonner


class ObjectifHorsNoyau(ValueError):
    """L'objectif demandé existe dans le référentiel mais n'appartient pas au noyau travaillé par le tuteur."""


@dataclass(frozen=True)
class ParametresObjectif:
    """Section objectif de configs/demonstrateur.yaml.

    types_arcs_chemin : types d'arcs suivis pour remonter le chemin vers l'objectif ;
    nb_prerequis_proposes : nombre maximal de prérequis proposés à l'apprenant ;
    ordre_prerequis : ordre des prérequis proposés (tuteur/ordre_prerequis.py ; C2, 18/12/2026).
    """

    types_arcs_chemin: tuple[str, ...]
    nb_prerequis_proposes: int
    ordre_prerequis: str


@dataclass(frozen=True)
class PrerequisPropose:
    """Compétence du chemin que le tuteur propose de consolider avant l'objectif."""

    competence: str
    maitrise: float
    exercice_id: str
    score: float
    direct: bool  # vrai si c'est un prérequis direct de l'objectif (sinon : prérequis d'un prérequis)


@dataclass(frozen=True)
class RecommandationObjectif:
    """Recommandation sur l'objectif, état de l'objectif et prérequis proposés.

    ordre_version : version de l'ordre appliqué aux prérequis ; signalement : avertissement de l'ordre (par
    exemple, aucun arc validé : ordre indicatif), None sinon. Ni l'un ni l'autre n'est encore renvoyé par l'API.
    """

    recommandation: Recommandation
    objectif: str
    atteint: bool
    prerequis_proposes: list[PrerequisPropose] = field(default_factory=list)
    ordre_version: str = ""
    signalement: str | None = None


def chemin_vers(referentiel: Referentiel, objectif: str, types: tuple[str, ...]) -> set[str]:
    """Ancêtres de l'objectif dans le graphe, en ne suivant que les arcs des types donnés (objectif exclu)."""
    vus: set[str] = set()
    a_voir = [objectif]
    while a_voir:
        cible = a_voir.pop()
        for source, _, donnees in referentiel.graphe.in_edges(cible, data=True):
            if donnees["type"] in types and source not in vus:
                vus.add(source)
                a_voir.append(source)
    vus.discard(objectif)
    return vus


def recommander_vers_objectif(recommandeur: Recommandeur, referentiel: Referentiel, configuration: dict,
                              contexte: Contexte, objectif: str, politique: str,
                              parametres: ParametresObjectif) -> RecommandationObjectif:
    """Recommande un exercice de l'objectif et propose les prérequis à consolider.

    Paramètres : recommandeur (banque complète du démonstrateur), referentiel, configuration
        (recommandation.yaml), contexte (maîtrises AVANT la prochaine réponse), objectif (compétence du noyau),
        politique (P0, P1 ou P2), parametres (section objectif de demonstrateur.yaml).
    Renvoie : la recommandation ; atteint est vrai si l'objectif est déjà maîtrisé selon la règle du
        recommandeur (aucun exercice n'est alors imposé, mais les prérequis restent proposés s'il en reste).
    Lève : ObjectifHorsNoyau si l'objectif n'est pas une compétence du noyau.
    """
    if objectif not in referentiel.noyau:
        raise ObjectifHorsNoyau(objectif)

    maitrisees = recommandeur.maitrisees(contexte)
    atteint = objectif in maitrisees
    banque_objectif = [e for e in recommandeur.banque if e.competence == objectif]
    # Même politique, même configuration, banque restreinte à l'objectif : P2 ne peut choisir que lui.
    recommandation = Recommandeur(referentiel, banque_objectif, configuration).recommander(contexte, politique)

    directs = {s for s, _, d in referentiel.graphe.in_edges(objectif, data=True) if d["type"] in parametres.types_arcs_chemin}
    proposes: list[PrerequisPropose] = []
    for c in sorted(chemin_vers(referentiel, objectif, parametres.types_arcs_chemin)):
        if c in maitrisees:
            continue
        exercice: Exercice | None = recommandeur.choisir_exercice(contexte, c)
        if exercice is None:
            continue
        m = recommandeur.m(contexte, c)
        score = (1 - m) * recommandeur.preparation(contexte, c) * recommandeur.diversite(contexte, c)
        proposes.append(PrerequisPropose(c, m, exercice.id, score, c in directs))
    ordonnes, version, signalement = ordonner(proposes, parametres.ordre_prerequis, referentiel, objectif)
    return RecommandationObjectif(recommandation, objectif, atteint, ordonnes[: parametres.nb_prerequis_proposes],
                                  version, signalement)
