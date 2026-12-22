"""Route GET /etat/{apprenant_id} : maîtrise par compétence observée et historique d'un apprenant.

Jalon : S5 (démonstrateur) ; fichier issu du découpage de api/app.py (journal du 11/12/2026).
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Request

from pfa08.api.acces import verifier_acces
from pfa08.api.dependances import obtenir_tuteur
from pfa08.tuteur.service import Tuteur

router = APIRouter()


# response_model=None : réponse non typée, comme avant le découpage (schéma OpenAPI inchangé).
@router.get("/etat/{apprenant_id}", response_model=None)
def etat(apprenant_id: str, request: Request, tuteur: Tuteur = Depends(obtenir_tuteur)) -> dict[str, Any]:
    """Renvoie {"apprenant_id", "maitrise": {competence: prior}, "historique": [[exercice_id, correct], ...],
    "declarees_maitrisees": [competence, ...]} (décision du tuteur, ajoutée le 16/12/2026, étape B1),
    "avancement": {competence: {"valides", "total"}}} (exercices de la banque réussis, PARCOURS-1, 22/12/2026).

    Un apprenant inconnu obtient une maîtrise et un historique vides (200, pas 404).
    UI-1 : 401/403 si apprenant_id est un compte et que la requête n'en porte pas la session (api/acces.py).
    """
    verifier_acces(request, apprenant_id)
    return {"apprenant_id": apprenant_id, **tuteur.etat(apprenant_id)}
