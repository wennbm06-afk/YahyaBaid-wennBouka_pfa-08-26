"""Contrat de persistance attendu par le tuteur : protocoles Stockage et EnregistrementInteraction.

Rôle : décrire ce que tuteur/service.py attend du stockage, sans dépendre de api/ (StockageMemoire et
StockagePostgres, dans api/stockage.py, le satisfont par typage structurel, sans héritage).
Jalons : défini dans service.py au découpage du 11/12/2026 ; déplacé ici en S8, B2 (16/12/2026), quand les trois
méthodes des incidents de correction l'ont allongé (service.py approchait 300 lignes).
S8, B3 (17/12/2026) : traiter reçoit la version de l'état (tuteur/version_etat.py) ; méthode emettre
(recommandation idempotente, tuteur/emission.py).
HISTO-1 (23/12/2026) : méthode reponses_passees (historique détaillé, tuteur/historique.py).
"""
from __future__ import annotations

import uuid
from typing import Any, Callable, Protocol

from pfa08.knowledge_tracing.etat import MiseAJour
from pfa08.tuteur.emission import LigneRecommandation
from pfa08.tuteur.historique import ReponsePassee
from pfa08.tuteur.incidents import IncidentCorrection
from pfa08.tuteur.version_etat import VersionEtat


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
                modele: str, version: VersionEtat) -> EnregistrementInteraction:
        """Applique calcul au prior courant (L0 si la compétence n'a jamais été vue) et l'enregistre.

        L'interaction et l'état (avec sa version) sont écrits ensemble ou pas du tout (transaction en PostgreSQL).
        """
        ...

    def maitrises(self, apprenant: str) -> dict[str, float]:
        """Prior courant de chaque compétence déjà observée pour cet apprenant."""
        ...

    def historique(self, apprenant: str) -> list[tuple[str, bool]]:
        """Suite chronologique des (exercice_id, correct) de l'apprenant."""
        ...

    def reponses_passees(self, apprenant: str, limite: int) -> list[ReponsePassee]:
        """Les `limite` dernières réponses comptées de l'apprenant, de la plus récente à la plus ancienne (HISTO-1)."""
        ...

    def incidents_passes(self, apprenant: str, limite: int) -> list[ReponsePassee]:
        """Les `limite` derniers incidents de l'apprenant (comptee = faux, statut = verdict), le plus récent d'abord (HISTO-2)."""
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

    def emettre(self, emission_id: uuid.UUID, apprenant: str, demande: dict[str, Any],
                calcul: Callable[[], tuple[dict[str, Any], LigneRecommandation | None]]) -> tuple[dict[str, Any], bool]:
        """Émission idempotente : réponse gardée si l'identifiant est connu, sinon calcul, écriture et réponse.

        Renvoie : (réponse, rejouée). Lève : EmissionNonConforme si l'identifiant a servi pour une autre demande.
        """
        ...
