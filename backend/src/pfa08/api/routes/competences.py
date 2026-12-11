"""Route GET /competences : référentiel (noms, noyau, prérequis) et paramètres d'affichage de la maîtrise.

Sert l'écran de progression du frontend. Jalon : construction de l'application, étape 3 (journal du 11/12/2026).
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends

from pfa08.api.contrats import ReferentielPublic
from pfa08.api.dependances import obtenir_tuteur
from pfa08.tuteur.service import Tuteur

router = APIRouter()


@router.get("/competences", response_model=ReferentielPublic)
def lister_competences(tuteur: Tuteur = Depends(obtenir_tuteur)) -> dict[str, Any]:
    """Renvoie les 20 compétences avec leurs prérequis, le seuil de maîtrise et L0 (configuration K_ref)."""
    return tuteur.referentiel_public()
