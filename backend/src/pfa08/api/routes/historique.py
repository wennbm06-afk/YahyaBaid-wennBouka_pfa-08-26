"""Route GET /historique/{apprenant_id} : les dernières réponses comptées d'un apprenant (HISTO-1, 23/12/2026).

Pour la page Profil de l'interface (demande du binôme : revoir ses réponses et ses erreurs). Lecture seule.
Renvoie {"apprenant_id", "reponses_max", "reponses": [...]} ; chaque réponse : exercice_id, origine, competence,
enonce, horodatage (ISO 8601), correct, statut_execution, code (celui que l'apprenant a envoyé), correction_vue.
Jamais les tests ni la solution de référence (logique dans tuteur/historique.py).
Accès : comme GET /etat, 401/403 si apprenant_id est un compte et que la requête n'en porte pas la session.
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Request

from pfa08.api.acces import verifier_acces
from pfa08.api.dependances import obtenir_tuteur
from pfa08.tuteur.historique import historique_detaille
from pfa08.tuteur.service import Tuteur

router = APIRouter()


@router.get("/historique/{apprenant_id}", response_model=None)
def historique(apprenant_id: str, request: Request, tuteur: Tuteur = Depends(obtenir_tuteur)) -> dict[str, Any]:
    """Réponses comptées de la plus récente à la plus ancienne, au plus reponses_max (configs/demonstrateur.yaml).

    Un apprenant inconnu obtient une liste vide (200, pas 404), comme pour GET /etat.
    """
    verifier_acces(request, apprenant_id)
    return {"apprenant_id": apprenant_id, "reponses_max": tuteur.reponses_max,
            "reponses": historique_detaille(tuteur, apprenant_id)}
