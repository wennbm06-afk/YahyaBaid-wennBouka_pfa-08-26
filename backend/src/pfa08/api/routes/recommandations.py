"""Route GET /recommandations/{apprenant_id} : exercice suivant et justification, selon P0, P1 ou P2.

Jalons : S5 (politiques), S6 (noms P0-P2, anciens noms R0-R2 refusés) ; découpage de api/app.py
(journal du 11/12/2026).
"""
from __future__ import annotations

from fastapi import APIRouter, Depends

from pfa08.api.contrats import NomPolitique, Recommandation
from pfa08.api.dependances import obtenir_tuteur
from pfa08.tuteur.service import Tuteur

router = APIRouter()


@router.get("/recommandations/{apprenant_id}", response_model=Recommandation)
def recommander(apprenant_id: str, politique: NomPolitique = "P2",
                tuteur: Tuteur = Depends(obtenir_tuteur)) -> Recommandation:
    """Renvoie la recommandation de la politique demandée (P2 par défaut).

    La validation du nom (P0, P1, P2 ; R0-R2 refusés, sans alias) est faite par FastAPI via NomPolitique :
    un nom invalide donne 422.
    """
    rec = tuteur.recommander(apprenant_id, politique)
    return Recommandation(statut=rec.statut, politique=politique, exercice_id=rec.exercice.id if rec.exercice else None,
                          score=rec.score, justification=rec.justification)
