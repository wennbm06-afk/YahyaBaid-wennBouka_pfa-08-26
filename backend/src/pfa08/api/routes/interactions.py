"""Route POST /interactions : soumission du code d'un exercice par un apprenant.

Valide SoumissionReponse, délègue correction et mise à jour BKT au tuteur, renvoie ResultatInteraction.
Jalon : S5 (persistance, idempotence par requete_id) ; découpage de api/app.py (journal du 11/12/2026).
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from pfa08.api.contrats import EtatMaitrise, ResultatInteraction, SoumissionReponse
from pfa08.api.dependances import obtenir_tuteur
from pfa08.tuteur.service import ExerciceInconnu, Tuteur

router = APIRouter()


@router.post("/interactions", response_model=ResultatInteraction)
def soumettre(s: SoumissionReponse, tuteur: Tuteur = Depends(obtenir_tuteur)) -> ResultatInteraction:
    """Corrige la soumission et renvoie la correction et la mise à jour de la maîtrise.

    Réponses : 200 avec ResultatInteraction ; 404 si l'exercice est inconnu ; 422 si l'entrée est invalide
    (validation Pydantic : champ manquant, code de plus de 20 000 caractères, requete_id non UUID).
    """
    try:
        e = tuteur.soumettre(s.apprenant_id, s.exercice_id, s.code, s.requete_id)
    except ExerciceInconnu:
        raise HTTPException(404, "exercice inconnu") from None
    return ResultatInteraction(
        interaction_id=e.interaction_id, correct=e.correct, statut_execution=e.statut_execution,
        maitrise=EtatMaitrise(competence_id=e.competence_id, p_predite=e.maj.p_predite, l_posterior=e.maj.l_posterior,
                              l_prior_suivant=e.maj.l_prior_suivant, modele=e.modele),
        declaree_maitrisee=e.competence_id in tuteur.declarees_maitrisees(s.apprenant_id))
