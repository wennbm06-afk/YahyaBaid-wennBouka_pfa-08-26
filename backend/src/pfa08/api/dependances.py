"""Dépendances FastAPI partagées par les routes : accès au tuteur de l'application.

Rôle : donner à chaque route le Tuteur créé par creer_app (app.state.tuteur), sans variable globale, pour
que les tests puissent créer plusieurs applications indépendantes (stockage en mémoire ou PostgreSQL).
Découpage de l'étape 2 de la construction de l'application (journal du 11/12/2026) ; assistant d'aide : RAG-4
(journal du 20/12/2026).
"""
from __future__ import annotations

from fastapi import Request

from pfa08.corrections.service import ServiceCorrections
from pfa08.tuteur.service import Tuteur
from pfa08.tutoring.cours import MiniCours
from pfa08.tutoring.reponse import AssistantAide


def obtenir_tuteur(request: Request) -> Tuteur:
    """Renvoie le tuteur attaché à l'application qui traite la requête (posé par api.app.creer_app)."""
    return request.app.state.tuteur


def obtenir_assistant(request: Request) -> AssistantAide:
    """Renvoie l'assistant d'aide (RAG, temps 1) attaché à l'application (posé par api.app.creer_app)."""
    return request.app.state.assistant


def obtenir_cours(request: Request) -> tuple[dict[str, MiniCours], str, str]:
    """Renvoie les mini-cours (par compétence), le titre et la version du document cité (COURS-1, creer_app)."""
    return request.app.state.cours


def obtenir_corrections(request: Request) -> ServiceCorrections:
    """Renvoie le service des corrections vues (CORR-1, posé par api.app.creer_app)."""
    return request.app.state.corrections
