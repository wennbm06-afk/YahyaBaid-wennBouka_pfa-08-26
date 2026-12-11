"""Routes GET /exercices et GET /exercices/{exercice_id} : énoncés des exercices, sans tests ni solution.

Sert l'écran d'exercice du frontend. Les tests et la solution restent côté serveur : ils ne servent qu'à la
correction (POST /interactions). Jalon : construction de l'application, étape 3 (journal du 11/12/2026).
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from pfa08.api.contrats import ExercicePublic
from pfa08.api.dependances import obtenir_tuteur
from pfa08.tuteur.service import CompetenceInconnue, ExerciceInconnu, Tuteur

router = APIRouter()


@router.get("/exercices", response_model=list[ExercicePublic])
def lister_exercices(competence: str | None = None, tuteur: Tuteur = Depends(obtenir_tuteur)) -> list[dict[str, Any]]:
    """Renvoie les exercices de la banque, ou ceux d'une compétence (?competence=C05).

    Réponses : 200 (liste, vide si la compétence n'a pas d'exercice) ; 404 si la compétence est inconnue.
    """
    try:
        return tuteur.exercices_publics(competence)
    except CompetenceInconnue:
        raise HTTPException(404, "compétence inconnue") from None


@router.get("/exercices/{exercice_id}", response_model=ExercicePublic)
def lire_exercice(exercice_id: str, tuteur: Tuteur = Depends(obtenir_tuteur)) -> dict[str, Any]:
    """Renvoie l'énoncé, la compétence et la difficulté d'un exercice. Réponses : 200 ; 404 si inconnu."""
    try:
        return tuteur.exercice_public(exercice_id)
    except ExerciceInconnu:
        raise HTTPException(404, "exercice inconnu") from None
