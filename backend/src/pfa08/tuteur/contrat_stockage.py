"""Contrat de persistance attendu par le tuteur : protocoles Stockage et EnregistrementInteraction.

Rôle : décrire ce que tuteur/service.py attend du stockage, sans dépendre de api/ (StockageMemoire et
StockagePostgres, dans api/stockage.py, le satisfont par typage structurel, sans héritage).
Jalons : défini dans service.py au découpage du 11/12/2026 ; déplacé ici en S8, B2 (16/12/2026), quand les trois
méthodes des incidents de correction l'ont allongé (service.py approchait 300 lignes). Contenu inchangé sinon.
"""
from __future__ import annotations

import uuid
from typing import Callable, Protocol

from pfa08.knowledge_tracing.etat import MiseAJour
from pfa08.tuteur.incidents import IncidentCorrection


class EnregistrementInteraction(Protocol):
    """Résultat d'une interaction traitée par le stockage (api.stockage.Enregistrement le satisfait)."""

    interaction_id: int
    correct: bool
    statut_execution: str
    competence_id: str
    maj: MiseAJour
    modele: str


class Stockage(Protocol):
    """Contrat de persistance attendu par le tuteur (StockageMemoire et StockagePostgres le satisfont).

    Défini ici, et non importé de api/, pour que la logique métier ne dépende pas de la couche web :
    le typage est structurel (aucun héritage requis).
    """

    def traiter(self, apprenant: str, exercice_id: str, competence: str, requete_id: uuid.UUID, reponse: str,
                correct: bool, statut: str, l0: float, calcul: Callable[[float], MiseAJour],
                modele: str) -> EnregistrementInteraction:
        """Applique calcul au prior courant (L0 si la compétence n'a jamais été vue) et l'enregistre."""
        ...

    def maitrises(self, apprenant: str) -> dict[str, float]:
        """Prior courant de chaque compétence déjà observée pour cet apprenant."""
        ...

    def historique(self, apprenant: str) -> list[tuple[str, bool]]:
        """Suite chronologique des (exercice_id, correct) de l'apprenant."""
        ...

    def enregistrer_recommandation(self, apprenant: str, exercice_id: str, politique: str, score: float,
                                   justification: dict) -> None:
        """Garde la trace d'une recommandation émise (sans effet en mémoire)."""
        ...

    def interaction_existante(self, requete_id: uuid.UUID) -> EnregistrementInteraction | None:
        """Interaction déjà comptée pour cette requête (rejeu idempotent), ou None."""
        ...

    def reponses_incidents(self, requete_id: uuid.UUID) -> list[str]:
        """Codes des incidents déjà enregistrés pour cette requête (contrôle du rejeu, B2)."""
        ...

    def enregistrer_incident(self, apprenant: str, exercice_id: str, competence: str, requete_id: uuid.UUID,
                             reponse: str, verdict: str, detail: str, version_correcteur: str) -> IncidentCorrection:
        """Enregistre un incident horodaté, sans toucher à l'estimation BKT ni à l'historique des réponses."""
        ...
