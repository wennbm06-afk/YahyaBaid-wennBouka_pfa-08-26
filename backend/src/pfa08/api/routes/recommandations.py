"""Routes POST /recommandations, GET /recommandations/{apprenant_id} (dépréciée) et GET .../apercu.

POST /recommandations (S8, B3, 17/12/2026) : émission idempotente, identifiée par le client (emission_id) ; c'est la
route à utiliser pour obtenir ET enregistrer une recommandation. Le GET qui enregistre reste servi pour la
compatibilité, marqué « déprécié » : un GET répété ajoutait une ligne à l'historique à chaque appel.
GET /recommandations/{apprenant_id} choisit l'exercice suivant et enregistre la recommandation (comportement S5) ; la seconde fait le
même calcul sans rien enregistrer, pour l'écran de progression. Le paramètre facultatif objectif (Cxx) demande
un exercice de la compétence choisie par l'apprenant, avec les prérequis proposés (tuteur/objectif.py).
Jalons : S5 (politiques), S6 (noms P0-P2, anciens noms R0-R2 refusés) ; découpage de api/app.py
(journal du 11/12/2026) ; aperçu sans enregistrement (journal du 12/12/2026) ; objectif (journal du 13/12/2026) ;
UI-1 (22/12/2026) : 401/403 si apprenant_id est un compte et que la requête n'en porte pas la session (api/acces.py).
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from pfa08.api.acces import verifier_acces
from pfa08.api.contrats import DemandeRecommandation, NomPolitique, PrerequisPropose, Recommandation
from pfa08.api.dependances import obtenir_tuteur
from pfa08.recommendation.politiques import Recommandation as RecommandationMoteur
from pfa08.tuteur.emission import EmissionNonConforme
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


@router.post("/recommandations", response_model=Recommandation)
def emettre(d: DemandeRecommandation, request: Request, tuteur: Tuteur = Depends(obtenir_tuteur)) -> Recommandation:
    """Émet la recommandation demandée et l'enregistre, une seule fois par emission_id.

    Réponses : 200 avec la recommandation (la même, à l'identique, si l'émission est renvoyée) ; 404 si l'objectif
    est inconnu ; 409 si emission_id a déjà servi pour une autre demande ; 422 si l'entrée est invalide (politique
    hors P0-P2, objectif hors noyau, emission_id absent ou non UUID).
    """
    verifier_acces(request, d.apprenant_id)
    def mettre_en_forme(resultat) -> dict:
        contrat = _contrat(resultat, d.politique) if d.objectif is None else _contrat_objectif(resultat, d.politique)
        return contrat.model_dump(mode="json")

    try:
        reponse, _ = tuteur.emettre_recommandation(d.emission_id, d.apprenant_id, d.politique, d.objectif, mettre_en_forme)
    except EmissionNonConforme:
        raise HTTPException(409, "emission_id déjà utilisé pour une autre demande") from None
    except CompetenceInconnue:
        raise HTTPException(404, "compétence inconnue") from None
    except ObjectifHorsNoyau:
        raise HTTPException(422, "objectif hors du noyau travaillé par le tuteur") from None
    return Recommandation(**reponse)


@router.get("/recommandations/{apprenant_id}", response_model=Recommandation, deprecated=True)
def recommander(apprenant_id: str, request: Request, politique: NomPolitique = "P2", objectif: str | None = None,
                tuteur: Tuteur = Depends(obtenir_tuteur)) -> Recommandation:
    """DÉPRÉCIÉE (B3, 17/12/2026) : utiliser POST /recommandations. Recommande et enregistre à chaque appel.

    La validation du nom (P0, P1, P2 ; R0-R2 refusés, sans alias) est faite par FastAPI via NomPolitique :
    un nom invalide donne 422. objectif : compétence choisie par l'apprenant (404 si inconnue, 422 si hors noyau).
    """
    verifier_acces(request, apprenant_id)
    return _repondre(tuteur, apprenant_id, politique, objectif, enregistrer=True)


@router.get("/recommandations/{apprenant_id}/apercu", response_model=Recommandation)
def apercu_recommandation(apprenant_id: str, request: Request, politique: NomPolitique = "P2",
                          objectif: str | None = None, tuteur: Tuteur = Depends(obtenir_tuteur)) -> Recommandation:
    """Renvoie la même recommandation que GET /recommandations/{apprenant_id}, sans l'enregistrer.

    Sert à afficher la justification sur l'écran de progression : consulter sa progression ne doit pas
    ajouter une recommandation à l'historique (PostgreSQL, table recommandation).
    """
    verifier_acces(request, apprenant_id)
    return _repondre(tuteur, apprenant_id, politique, objectif, enregistrer=False)
