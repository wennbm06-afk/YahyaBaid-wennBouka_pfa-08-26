"""Routes POST /corrections et POST /essais (CORR-1, 22/12/2026, demande du binôme).

POST /corrections : montre la solution de référence d'un exercice (jamais ses tests), note la correction comme vue
et propose un exercice similaire (même compétence) pour valider. Dès lors, cet exercice n'est plus compté pour
l'apprenant : POST /interactions répond 409, et POST /essais le corrige sans rien enregistrer.
GET /corrections/{apprenant} : exercices dont l'apprenant a vu la correction (l'écran d'exercice en a besoin quand
le tuteur recommande de nouveau l'un d'eux). Règles : pfa08/corrections/service.py. Contrôle d'accès : celui des autres routes (api/acces.py, UI-1).
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from pfa08.api.acces import verifier_acces
from pfa08.api.contrats_corrections import CorrectionPublique, DemandeCorrection, DemandeEssai, ResultatEssai
from pfa08.api.dependances import obtenir_corrections, obtenir_tuteur
from pfa08.corrections.service import ServiceCorrections
from pfa08.domain_model.sandbox import VERDICTS_PEDAGOGIQUES
from pfa08.tuteur.service import ExerciceInconnu, Tuteur

router = APIRouter()


@router.post("/corrections", response_model=CorrectionPublique)
def montrer_correction(d: DemandeCorrection, request: Request,
                       corrections: ServiceCorrections = Depends(obtenir_corrections)) -> CorrectionPublique:
    """Renvoie la solution de référence et l'exercice similaire. Réponses : 200 ; 404 exercice inconnu ; 401/403."""
    verifier_acces(request, d.apprenant_id)
    try:
        exercice, similaire = corrections.montrer(d.apprenant_id, d.exercice_id)
    except KeyError:
        raise HTTPException(404, "exercice inconnu") from None
    return CorrectionPublique(exercice_id=exercice["id"], competence_id=exercice["competence"],
                              solution=exercice["solution"], exercice_similaire=similaire)


@router.get("/corrections/{apprenant_id}", response_model=list[str])
def corrections_vues(apprenant_id: str, request: Request,
                     corrections: ServiceCorrections = Depends(obtenir_corrections)) -> list[str]:
    """Identifiants des exercices dont l'apprenant a vu la correction, triés. Réponses : 200 ; 401/403."""
    verifier_acces(request, apprenant_id)
    return sorted(corrections.depot.vues(apprenant_id))


@router.post("/essais", response_model=ResultatEssai)
def essayer(d: DemandeEssai, request: Request, tuteur: Tuteur = Depends(obtenir_tuteur)) -> ResultatEssai:
    """Corrige le code sans l'enregistrer ni toucher à l'estimation BKT. Réponses : 200 ; 404 ; 422 ; 401/403."""
    verifier_acces(request, d.apprenant_id)
    try:
        r = tuteur.essayer(d.exercice_id, d.code)
    except ExerciceInconnu:
        raise HTTPException(404, "exercice inconnu") from None
    return ResultatEssai(correct=r.reussi if r.verdict in VERDICTS_PEDAGOGIQUES else None,
                         statut_execution=r.statut, verdict=r.verdict)
