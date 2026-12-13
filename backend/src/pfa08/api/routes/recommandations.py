"""Routes GET /recommandations/{apprenant_id} et GET /recommandations/{apprenant_id}/apercu.

La première choisit l'exercice suivant et enregistre la recommandation (comportement S5) ; la seconde fait le
même calcul sans rien enregistrer, pour l'écran de progression. Le paramètre facultatif objectif (Cxx) demande
un exercice de la compétence choisie par l'apprenant, avec les prérequis proposés (tuteur/objectif.py).
Jalons : S5 (politiques), S6 (noms P0-P2, anciens noms R0-R2 refusés) ; découpage de api/app.py
(journal du 11/12/2026) ; aperçu sans enregistrement (journal du 12/12/2026) ; objectif (journal du 13/12/2026).
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from pfa08.api.contrats import NomPolitique, PrerequisPropose, Recommandation
from pfa08.api.dependances import obtenir_tuteur
from pfa08.recommendation.politiques import Recommandation as RecommandationMoteur
from pfa08.tuteur.objectif import ObjectifHorsNoyau, RecommandationObjectif
from pfa08.tuteur.service import CompetenceInconnue, Tuteur

router = APIRouter()


def _contrat(rec: RecommandationMoteur, politique: str) -> Recommandation:
    """Met la recommandation du moteur au format du contrat d'API (aucun calcul)."""
    return Recommandation(statut=rec.statut, politique=politique, exercice_id=rec.exercice.id if rec.exercice else None,
                          score=rec.score, justification=rec.justification)


def _contrat_objectif(res: RecommandationObjectif, politique: str) -> Recommandation:
    """Met la recommandation vers un objectif au format du contrat d'API (aucun calcul)."""
    base = _contrat(res.recommandation, politique)
    return base.model_copy(update={
        "statut": "objectif_atteint" if res.atteint else base.statut,
        "objectif": res.objectif,
        "prerequis_proposes": [PrerequisPropose(competence=p.competence, maitrise=p.maitrise, exercice_id=p.exercice_id,
                                                score=p.score, direct=p.direct) for p in res.prerequis_proposes]})


def _repondre(tuteur: Tuteur, apprenant_id: str, politique: str, objectif: str | None,
              enregistrer: bool) -> Recommandation:
    """Appelle le tuteur (avec ou sans objectif) et traduit ses erreurs en codes HTTP."""
    if objectif is None:
        return _contrat(tuteur.recommander(apprenant_id, politique, enregistrer=enregistrer), politique)
    try:
        return _contrat_objectif(tuteur.recommander_objectif(apprenant_id, objectif, politique, enregistrer), politique)
    except CompetenceInconnue:
        raise HTTPException(404, "compétence inconnue") from None
    except ObjectifHorsNoyau:
        raise HTTPException(422, "objectif hors du noyau travaillé par le tuteur") from None


@router.get("/recommandations/{apprenant_id}", response_model=Recommandation)
def recommander(apprenant_id: str, politique: NomPolitique = "P2", objectif: str | None = None,
                tuteur: Tuteur = Depends(obtenir_tuteur)) -> Recommandation:
    """Renvoie la recommandation de la politique demandée (P2 par défaut) et l'enregistre.

    La validation du nom (P0, P1, P2 ; R0-R2 refusés, sans alias) est faite par FastAPI via NomPolitique :
    un nom invalide donne 422. objectif : compétence choisie par l'apprenant (404 si inconnue, 422 si hors noyau).
    """
    return _repondre(tuteur, apprenant_id, politique, objectif, enregistrer=True)


@router.get("/recommandations/{apprenant_id}/apercu", response_model=Recommandation)
def apercu_recommandation(apprenant_id: str, politique: NomPolitique = "P2", objectif: str | None = None,
                          tuteur: Tuteur = Depends(obtenir_tuteur)) -> Recommandation:
    """Renvoie la même recommandation que GET /recommandations/{apprenant_id}, sans l'enregistrer.

    Sert à afficher la justification sur l'écran de progression : consulter sa progression ne doit pas
    ajouter une recommandation à l'historique (PostgreSQL, table recommandation).
    """
    return _repondre(tuteur, apprenant_id, politique, objectif, enregistrer=False)
