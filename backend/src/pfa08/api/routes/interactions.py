"""Route POST /interactions : soumission du code d'un exercice par un apprenant.

Valide SoumissionReponse, délègue correction et mise à jour BKT au tuteur, renvoie ResultatInteraction.
Jalon : S5 (persistance, idempotence par requete_id) ; découpage de api/app.py (journal du 11/12/2026) ;
S8, B2 (16/12/2026) : verdict de correction, incidents sans mise à jour BKT, rejeu contrôlé (409 si non conforme).
CORR-1 (22/12/2026) : un exercice dont l'apprenant a vu la correction n'est plus compté (409) ; POST /essais.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from pfa08.api.acces import verifier_acces
from pfa08.api.contrats import EtatMaitrise, IncidentPublic, ResultatInteraction, SoumissionReponse
from pfa08.api.dependances import obtenir_corrections, obtenir_tuteur
from pfa08.corrections.service import ServiceCorrections
from pfa08.domain_model.sandbox import VERDICTS
from pfa08.tuteur.incidents import IncidentCorrection, RejeuNonConforme
from pfa08.tuteur.service import ExerciceInconnu, Tuteur

router = APIRouter()


@router.post("/interactions", response_model=ResultatInteraction)
def soumettre(s: SoumissionReponse, request: Request, tuteur: Tuteur = Depends(obtenir_tuteur),
               corrections: ServiceCorrections = Depends(obtenir_corrections)) -> ResultatInteraction:
    """Corrige la soumission et renvoie le verdict et, s'il porte sur la réponse, la mise à jour de la maîtrise.

    Réponses : 200 avec ResultatInteraction (verdict pédagogique, ou incident : maitrise et interaction_id à None) ;
    404 si l'exercice est inconnu ; 409 si la requête rejouée après un incident porte un autre code ;
    422 si l'entrée est invalide (champ manquant, code de plus de 20 000 caractères, requete_id non UUID) ;
    UI-1 : 401/403 si apprenant_id est un compte et que la requête n'en porte pas la session (api/acces.py).
    CORR-1 : 409 si l'apprenant a vu la correction de cet exercice (essai possible par POST /essais, non compté).
    """
    verifier_acces(request, s.apprenant_id)
    if corrections.est_vue(s.apprenant_id, s.exercice_id):
        raise HTTPException(409, "correction déjà vue : cet exercice n'est plus compté, faire l'exercice similaire")
    try:
        e = tuteur.soumettre(s.apprenant_id, s.exercice_id, s.code, s.requete_id)
    except ExerciceInconnu:
        raise HTTPException(404, "exercice inconnu") from None
    except RejeuNonConforme:
        raise HTTPException(409, "requête déjà utilisée pour un autre code : envoyer une nouvelle requête") from None
    declaree = e.competence_id in tuteur.declarees_maitrisees(s.apprenant_id)
    if isinstance(e, IncidentCorrection):
        return ResultatInteraction(
            interaction_id=None, correct=None, statut_execution=e.verdict, verdict=e.verdict, maitrise=None,
            declaree_maitrisee=declaree,
            incident=IncidentPublic(incident_id=e.incident_id, horodatage=e.horodatage, rejouable=True))
    return ResultatInteraction(
        interaction_id=e.interaction_id, correct=e.correct, statut_execution=e.statut_execution,
        verdict=VERDICTS[e.statut_execution],
        maitrise=EtatMaitrise(competence_id=e.competence_id, p_predite=e.maj.p_predite, l_posterior=e.maj.l_posterior,
                              l_prior_suivant=e.maj.l_prior_suivant, modele=e.modele,
                              config_bkt=e.version.config_bkt if e.version else None,
                              version_correcteur=e.version.version_correcteur if e.version else None),
        declaree_maitrisee=declaree)
