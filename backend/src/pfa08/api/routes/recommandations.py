"""Routes GET /recommandations/{apprenant_id} et GET /recommandations/{apprenant_id}/apercu.

La première choisit l'exercice suivant et enregistre la recommandation (comportement S5) ; la seconde fait le
même calcul sans rien enregistrer, pour l'écran de progression.
Jalons : S5 (politiques), S6 (noms P0-P2, anciens noms R0-R2 refusés) ; découpage de api/app.py
(journal du 11/12/2026) ; aperçu sans enregistrement (journal du 12/12/2026).
"""
from __future__ import annotations

from fastapi import APIRouter, Depends

from pfa08.api.contrats import NomPolitique, Recommandation
from pfa08.api.dependances import obtenir_tuteur
from pfa08.recommendation.politiques import Recommandation as RecommandationMoteur
from pfa08.tuteur.service import Tuteur

router = APIRouter()


def _contrat(rec: RecommandationMoteur, politique: str) -> Recommandation:
    """Met la recommandation du moteur au format du contrat d'API (aucun calcul)."""
    return Recommandation(statut=rec.statut, politique=politique, exercice_id=rec.exercice.id if rec.exercice else None,
                          score=rec.score, justification=rec.justification)


@router.get("/recommandations/{apprenant_id}", response_model=Recommandation)
def recommander(apprenant_id: str, politique: NomPolitique = "P2",
                tuteur: Tuteur = Depends(obtenir_tuteur)) -> Recommandation:
    """Renvoie la recommandation de la politique demandée (P2 par défaut) et l'enregistre.

    La validation du nom (P0, P1, P2 ; R0-R2 refusés, sans alias) est faite par FastAPI via NomPolitique :
    un nom invalide donne 422.
    """
    return _contrat(tuteur.recommander(apprenant_id, politique), politique)


@router.get("/recommandations/{apprenant_id}/apercu", response_model=Recommandation)
def apercu_recommandation(apprenant_id: str, politique: NomPolitique = "P2",
                          tuteur: Tuteur = Depends(obtenir_tuteur)) -> Recommandation:
    """Renvoie la même recommandation que GET /recommandations/{apprenant_id}, sans l'enregistrer.

    Sert à afficher la justification sur l'écran de progression : consulter sa progression ne doit pas
    ajouter une recommandation à l'historique (PostgreSQL, table recommandation).
    """
    return _contrat(tuteur.recommander(apprenant_id, politique, enregistrer=False), politique)
