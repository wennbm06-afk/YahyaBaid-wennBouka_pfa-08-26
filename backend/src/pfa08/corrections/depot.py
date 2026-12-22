"""Dépôt des corrections vues (CORR-1, 22/12/2026) : contrat et version en mémoire.

Une correction vue est un couple (apprenant, exercice) : l'exercice n'est plus compté pour cet apprenant.
La version PostgreSQL (depot_postgres.py) a le même contrat ; l'API choisit selon son stockage (api/app.py).
"""
from __future__ import annotations

import threading
from datetime import datetime
from typing import Protocol


class DepotCorrections(Protocol):
    def noter(self, apprenant: str, exercice_id: str, quand: datetime) -> None: ...
    def vues(self, apprenant: str) -> set[str]: ...


class DepotCorrectionsMemoire:
    """Corrections vues, en mémoire (perdues à l'arrêt de l'API, comme le reste du stockage en mémoire)."""

    def __init__(self) -> None:
        self._vues: dict[str, set[str]] = {}
        self._verrou = threading.Lock()

    def noter(self, apprenant: str, exercice_id: str, quand: datetime) -> None:
        with self._verrou:
            self._vues.setdefault(apprenant, set()).add(exercice_id)

    def vues(self, apprenant: str) -> set[str]:
        with self._verrou:
            return set(self._vues.get(apprenant, set()))
