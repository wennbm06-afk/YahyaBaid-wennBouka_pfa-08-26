"""Dépendances FastAPI partagées par les routes : accès au tuteur de l'application.

Rôle : donner à chaque route le Tuteur créé par creer_app (app.state.tuteur), sans variable globale, pour
que les tests puissent créer plusieurs applications indépendantes (stockage en mémoire ou PostgreSQL).
Découpage de l'étape 2 de la construction de l'application (journal du 11/12/2026).
"""
from __future__ import annotations

from fastapi import Request

from pfa08.tuteur.service import Tuteur


def obtenir_tuteur(request: Request) -> Tuteur:
    """Renvoie le tuteur attaché à l'application qui traite la requête (posé par api.app.creer_app)."""
    return request.app.state.tuteur
