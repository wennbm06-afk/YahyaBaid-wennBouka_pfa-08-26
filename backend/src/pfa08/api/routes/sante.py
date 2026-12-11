"""Route GET /sante : état de l'API (banque chargée, type de stockage), pour vérifier un déploiement.

Jalon : S5 (démonstrateur) ; fichier issu du découpage de api/app.py (journal du 11/12/2026).
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends

from pfa08.api.dependances import obtenir_tuteur
from pfa08.tuteur.service import Tuteur

router = APIRouter()


# response_model=None : réponse non typée, comme avant le découpage (schéma OpenAPI inchangé).
@router.get("/sante", response_model=None)
def sante(tuteur: Tuteur = Depends(obtenir_tuteur)) -> dict[str, Any]:
    """Renvoie {"statut": "ok", "exercices_charges": n, "stockage": nom de la classe de stockage}."""
    return {"statut": "ok", "exercices_charges": tuteur.nombre_exercices,
            "stockage": type(tuteur.stockage).__name__}
