"""Route GET /cours/{competence_id} : mini-cours tiré du tutoriel officiel, montré avant un exercice (COURS-1).

La route ne lit ni n'écrit l'état de l'apprenant (aucune estimation BKT modifiée, rien d'enregistré) et ne renvoie
ni test ni solution : seulement des citations du tutoriel, contrôlées au démarrage (pfa08/tutoring/cours.py).
Contenu public, identique pour tous : aucune session n'est demandée.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from pfa08.api.contrats_cours import CoursPublic, EtapeCoursPublique
from pfa08.api.dependances import obtenir_cours, obtenir_tuteur
from pfa08.tuteur.service import Tuteur
from pfa08.tutoring.cours import MiniCours

router = APIRouter()


@router.get("/cours/{competence_id}", response_model=CoursPublic)
def lire_cours(competence_id: str, tuteur: Tuteur = Depends(obtenir_tuteur),
               cours: tuple[dict[str, MiniCours], str, str] = Depends(obtenir_cours)) -> CoursPublic:
    """Renvoie les étapes du mini-cours de la compétence (liste vide si le tutoriel ne la couvre pas).

    Réponses : 200 ; 404 si la compétence n'existe pas dans le référentiel.
    """
    competences = {c["id"]: c for c in tuteur.referentiel_public()["competences"]}
    if competence_id not in competences:
        raise HTTPException(404, "compétence inconnue")
    par_competence, document, version = cours
    mini = par_competence.get(competence_id)
    etapes = [EtapeCoursPublique(passage_id=e.passage_id, titre_section=e.titre_section, texte=e.texte, code=e.code)
              for e in (mini.etapes if mini else ())]
    return CoursPublic(competence_id=competence_id, nom=competences[competence_id]["nom"], document=document,
                       version=version, etapes=etapes)
