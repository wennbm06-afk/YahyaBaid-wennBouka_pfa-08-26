"""Émission idempotente d'une recommandation : POST /recommandations (S8, étape B3, 17/12/2026).

Rôle : décrire une demande de recommandation identifiée par le client (emission_id) et la règle de rejeu.
Jusqu'ici, GET /recommandations/{apprenant} calculait ET enregistrait une recommandation à chaque appel : un GET
répété (rechargement de page, double rendu de React en développement, nouvelle tentative du navigateur) ajoutait
autant de lignes à l'historique. Désormais :
  * la première émission d'un identifiant calcule la recommandation, l'enregistre et garde la réponse ;
  * la même émission renvoyée (même identifiant, même demande) rend la réponse gardée, sans calcul ni écriture,
    même si l'état de l'apprenant a changé entre-temps ;
  * le même identifiant avec une autre demande (autre apprenant, politique ou objectif) est refusé
    (EmissionNonConforme, 409 dans l'API).
Le GET reste servi pour la compatibilité, marqué « déprécié » dans le schéma OpenAPI.
Ce module n'importe rien de api/ ni de FastAPI.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class LigneRecommandation:
    """Ligne de la table recommandation (historique) : exercice, politique, score, justification."""

    exercice_id: str
    politique: str
    score: float
    justification: dict[str, Any]


class EmissionNonConforme(ValueError):
    """L'identifiant d'émission a déjà servi pour une autre demande."""


def demande(apprenant_id: str, politique: str, objectif: str | None) -> dict[str, Any]:
    """Demande comparée au rejeu : apprenant, politique, objectif (None si le tuteur choisit)."""
    return {"apprenant_id": apprenant_id, "politique": politique, "objectif": objectif}


def controler_emission(emission_id: Any, gardee: dict[str, Any], nouvelle: dict[str, Any]) -> None:
    """Lève EmissionNonConforme si la demande gardée pour cet identifiant diffère de la nouvelle."""
    if gardee != nouvelle:
        raise EmissionNonConforme(f"l'émission {emission_id} a déjà servi pour une autre demande")
