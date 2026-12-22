"""Route POST /aide : aide pédagogique citée, tirée du corpus contrôlé (RAG, temps 1, sans modèle de langage).

Contrat figé depuis S5 (api/contrats.py : DemandeAide -> ReponseAide), inchangé ici. La route ne lit ni n'écrit
l'état de l'apprenant : aucune estimation BKT n'est modifiée, aucune interaction n'est enregistrée, aucun code n'est
exécuté. apprenant_id n'est ni journalisé ni conservé (question ouverte n° 5 du plan, docs/plan_rag.md).
exercice_id, s'il est donné, doit désigner un exercice de la banque ; au temps 1 il ne sert pas à la recherche.
Un refus du garde-fou (réponse qui contiendrait une ligne de solution ou de test) est renvoyé comme une abstention.
Jalon : RAG-4 (journal du 20/12/2026).
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from pfa08.api.acces import verifier_acces
from pfa08.api.contrats import Citation, DemandeAide, ReponseAide
from pfa08.api.dependances import obtenir_assistant, obtenir_tuteur
from pfa08.tuteur.service import ExerciceInconnu, Tuteur
from pfa08.tutoring.reponse import AssistantAide

router = APIRouter()


@router.post("/aide", response_model=ReponseAide)
def demander_aide(d: DemandeAide, request: Request, tuteur: Tuteur = Depends(obtenir_tuteur),
                  assistant: AssistantAide = Depends(obtenir_assistant)) -> ReponseAide:
    """Renvoie des extraits cités du tutoriel, ou une abstention.

    Réponses : 200 (abstention=true si aucun passage ne couvre assez la question, ou si le garde-fou refuse) ;
    404 si exercice_id est donné et inconnu ; 422 si l'entrée est invalide (niveau_aide hors des quatre niveaux,
    question plus longue que la limite de configs/rag.yaml) ; UI-1 : 401/403 si apprenant_id est un compte et que
    la requête n'en porte pas la session (api/acces.py).
    """
    verifier_acces(request, d.apprenant_id)
    if len(d.question) > assistant.config["api"]["question_longueur_max"]:
        raise HTTPException(422, "question trop longue")
    if d.exercice_id is not None:
        try:
            tuteur.exercice_public(d.exercice_id)
        except ExerciceInconnu:
            raise HTTPException(404, "exercice inconnu") from None
    r = assistant.repondre(d.question, d.niveau_aide)
    return ReponseAide(reponse=r.reponse, abstention=r.abstention,
                       citations=[Citation(document=c.document, version=c.version, passage_id=c.passage_id)
                                  for c in r.citations])
