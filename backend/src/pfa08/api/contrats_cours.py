"""Contrat de la route GET /cours/{competence_id} : mini-cours montré avant un exercice (COURS-1, 22/12/2026).

Séparé de contrats.py (contrat figé depuis S5). Les étapes sont des citations du tutoriel officiel ; la source
(document et version) est renvoyée pour être affichée avec chaque mini-cours.
"""
from __future__ import annotations

from pydantic import BaseModel


class EtapeCoursPublique(BaseModel):
    passage_id: str            # « fichier#section » du tutoriel
    titre_section: str
    texte: str | None = None   # phrase citée
    code: str | None = None    # exemple cité (lignes « >>> » et « ... » : saisie ; autres lignes : affichage)


class CoursPublic(BaseModel):
    competence_id: str
    nom: str                   # nom de la compétence (référentiel)
    document: str              # titre du document cité
    version: str               # version du document cité
    etapes: list[EtapeCoursPublique]   # vide : le tutoriel n'a pas de section pour cette compétence
