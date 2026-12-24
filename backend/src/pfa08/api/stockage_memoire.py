"""Stockage en mémoire du démonstrateur : tests unitaires et démonstration sans base.

Même contrat que StockagePostgres (tuteur/contrat_stockage.py) : idempotence par requete_id, sérialisation des
mises à jour (verrou), incidents sans mise à jour (B2), états versionnés et émissions idempotentes (B3).
Séparé de stockage.py le 17/12/2026 (S8, étape B3). HISTO-1 (23/12/2026) : réponses passées détaillées.
"""
from __future__ import annotations

import threading
import uuid
from datetime import datetime, timezone
from typing import Any, Callable

from pfa08.api.stockage_commun import Enregistrement
from pfa08.knowledge_tracing.etat import MiseAJour
from pfa08.tuteur.emission import LigneRecommandation, controler_emission
from pfa08.tuteur.historique import ReponsePassee
from pfa08.tuteur.incidents import IncidentCorrection
from pfa08.tuteur.version_etat import VersionEtat


class StockageMemoire:
    """Stockage en mémoire : mêmes garanties que PostgreSQL dans un seul processus (verrous), rien sur disque."""

    def __init__(self):
        self._verrou = threading.Lock()
        self._verrou_emissions = threading.Lock()       # distinct : le calcul d'une émission relit l'état
        self._emissions: dict[uuid.UUID, tuple[dict[str, Any], dict[str, Any]]] = {}   # id -> (demande, réponse)
        self.recommandations: list[LigneRecommandation] = []      # historique, comme la table recommandation
        self._prior: dict[tuple[str, str], float] = {}
        self._par_requete: dict[uuid.UUID, Enregistrement] = {}
        self._historique: dict[str, list[tuple[str, bool]]] = {}
        self._reponses: dict[str, list[ReponsePassee]] = {}        # HISTO-1 : comme la table interaction
        self._incidents_par_apprenant: dict[str, list[ReponsePassee]] = {}   # HISTO-2 : comme incident_correction
        self._n = 0
        self._incidents: list[tuple[IncidentCorrection, str]] = []      # (incident, code soumis)

    def traiter(self, apprenant: str, exercice_id: str, competence: str, requete_id: uuid.UUID, reponse: str,
                correct: bool, statut: str, l0: float, calcul: Callable[[float], MiseAJour], modele: str,
                version: VersionEtat) -> Enregistrement:
        with self._verrou:
            if requete_id in self._par_requete:
                e = self._par_requete[requete_id]
                return Enregistrement(**{**e.__dict__, "rejoue": True})
            maj = calcul(self._prior.get((apprenant, competence), l0))    # une exception ici : rien n'est écrit
            self._prior[(apprenant, competence)] = maj.l_prior_suivant
            self._n += 1
            e = Enregistrement(self._n, correct, statut, competence, maj, modele, version=version)
            self._par_requete[requete_id] = e
            self._historique.setdefault(apprenant, []).append((exercice_id, correct))
            self._reponses.setdefault(apprenant, []).append(
                ReponsePassee(exercice_id, datetime.now(timezone.utc), correct, statut, reponse))
            return e

    def maitrises(self, apprenant: str) -> dict[str, float]:
        return {c: v for (a, c), v in self._prior.items() if a == apprenant}

    def historique(self, apprenant: str) -> list[tuple[str, bool]]:
        return list(self._historique.get(apprenant, []))

    def reponses_passees(self, apprenant: str, limite: int) -> list[ReponsePassee]:
        with self._verrou:
            return list(reversed(self._reponses.get(apprenant, [])))[:limite]

    def incidents_passes(self, apprenant: str, limite: int) -> list[ReponsePassee]:
        with self._verrou:
            return list(reversed(self._incidents_par_apprenant.get(apprenant, [])))[:limite]

    def enregistrer_recommandation(self, apprenant: str, exercice_id: str, politique: str, score: float, justification: dict):
        # Gardée depuis le 17/12/2026 (B3) : sans trace, l'idempotence de POST /recommandations n'était pas vérifiable
        # en mémoire. Ne change aucune réponse de l'API (aucune route ne relit cet historique).
        with self._verrou:
            self.recommandations.append(LigneRecommandation(exercice_id, politique, score, justification))

    def interaction_existante(self, requete_id: uuid.UUID) -> Enregistrement | None:
        with self._verrou:
            e = self._par_requete.get(requete_id)
            return None if e is None else Enregistrement(**{**e.__dict__, "rejoue": True})

    def reponses_incidents(self, requete_id: uuid.UUID) -> list[str]:
        with self._verrou:
            return [code for i, code in self._incidents if i.requete_id == requete_id]

    def enregistrer_incident(self, apprenant: str, exercice_id: str, competence: str, requete_id: uuid.UUID,
                             reponse: str, verdict: str, detail: str, version_correcteur: str) -> IncidentCorrection:
        with self._verrou:
            i = IncidentCorrection(len(self._incidents) + 1, requete_id, competence, verdict,
                                   datetime.now(timezone.utc), detail, version_correcteur)
            self._incidents.append((i, reponse))
            self._incidents_par_apprenant.setdefault(apprenant, []).append(
                ReponsePassee(exercice_id, i.horodatage, False, verdict, reponse, comptee=False))
            return i

    def incidents(self) -> list[IncidentCorrection]:
        """Incidents enregistrés, dans l'ordre (contrôle et tests ; pas de route publique)."""
        with self._verrou:
            return [i for i, _ in self._incidents]

    def emettre(self, emission_id: uuid.UUID, apprenant: str, demande: dict[str, Any],
                calcul: Callable[[], tuple[dict[str, Any], LigneRecommandation | None]]) -> tuple[dict[str, Any], bool]:
        with self._verrou_emissions:
            if emission_id in self._emissions:
                gardee, reponse = self._emissions[emission_id]
                controler_emission(emission_id, gardee, demande)
                return reponse, True
            reponse, ligne = calcul()                              # une exception ici : rien n'est écrit
            if ligne is not None:
                with self._verrou:
                    self.recommandations.append(ligne)
            self._emissions[emission_id] = (demande, reponse)
            return reponse, False
