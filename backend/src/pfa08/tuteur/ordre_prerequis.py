"""Ordre des prérequis proposés en mode objectif : trois ordres versionnés (S8, étape C2, 18/12/2026).

Arbitrage de l'encadrant (expertise S7, Q3, journal du 16/12/2026) : règle candidate = prérequis directs
obligatoires validés, puis autres directs, puis ancêtres ; P2 pour départager ; règle déterministe ; nouveau mode
versionné, comparé à l'ordre P2 historique et à un ordre direct simple ; suggestion signalée si aucun arc n'est
validé. Le mode actif est lu dans configs/demonstrateur.yaml (objectif.ordre_prerequis) ; le démonstrateur garde
l'ordre P2 historique tant que le binôme et l'encadrant n'en décident pas autrement.

Ordres (nom -> version enregistrée avec la proposition) :
  * p2_historique : score P2 décroissant, puis identifiant (comportement du 13/12/2026, inchangé) ;
  * direct_simple : prérequis directs avant ancêtres, puis identifiant ; n'utilise ni l'estimation BKT ni le score ;
  * candidat_s7q3 : rang 0 = direct par un arc obligatoire validé ; rang 1 = autre direct ; rang 2 = ancêtre ;
    dans un rang, score P2 décroissant, puis identifiant. Si l'objectif n'a aucun arc obligatoire validé entrant,
    l'ordre est rendu avec un signalement (suggestion indicative).
Ce module ne choisit ni ne filtre les prérequis (tuteur/objectif.py) : il ne fait que les ordonner.
"""
from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from pfa08.domain_model.graph import Referentiel

VERSIONS = {"p2_historique": "ordre-p2-v1", "direct_simple": "ordre-direct-v1", "candidat_s7q3": "ordre-candidat-s7q3-v1"}
SIGNALEMENT_SANS_ARC_VALIDE = "aucun arc obligatoire validé vers l'objectif : ordre indicatif"


class Propose(Protocol):
    competence: str
    score: float
    direct: bool


def arcs_obligatoires_valides(referentiel: Referentiel, objectif: str) -> set[str]:
    """Sources des arcs obligatoires ET validés qui entrent dans l'objectif."""
    return {s for s, _, d in referentiel.graphe.in_edges(objectif, data=True)
            if d["type"] == "obligatoire" and d["statut"] == "valide"}


def ordonner(proposes: Sequence[Propose], mode: str, referentiel: Referentiel,
             objectif: str) -> tuple[list, str, str | None]:
    """Ordonne les prérequis proposés selon le mode ; renvoie (liste ordonnée, version, signalement ou None).

    Lève ValueError pour un mode inconnu (pas de repli silencieux sur un autre ordre).
    """
    if mode not in VERSIONS:
        raise ValueError(f"ordre de prérequis inconnu : {mode} (attendu : {', '.join(VERSIONS)})")
    if mode == "p2_historique":
        return sorted(proposes, key=lambda p: (-p.score, p.competence)), VERSIONS[mode], None
    if mode == "direct_simple":
        return sorted(proposes, key=lambda p: (not p.direct, p.competence)), VERSIONS[mode], None
    valides = arcs_obligatoires_valides(referentiel, objectif)

    def rang(p: Propose) -> int:
        return 0 if p.competence in valides else (1 if p.direct else 2)
    signalement = None if valides else SIGNALEMENT_SANS_ARC_VALIDE
    return sorted(proposes, key=lambda p: (rang(p), -p.score, p.competence)), VERSIONS[mode], signalement
