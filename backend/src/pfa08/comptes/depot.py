"""Contrat de stockage des comptes et sa version en mémoire (étape UI-1, 22/12/2026).

Le pseudonyme est unique SANS tenir compte de la casse (« Alice » et « alice » ne peuvent pas coexister) ; il est
conservé tel qu'il a été choisi, et c'est cette forme qui sert d'identifiant d'apprenant. Les sessions sont rangées
par empreinte de jeton (mots_de_passe.empreinte_jeton), jamais par jeton.
La version PostgreSQL du même contrat est dans depot_postgres.py (table compte et session_compte).
SESSIONS-1 (23/12/2026) : appareil et dernière activité d'une session ; liste des sessions d'un compte.
"""
from __future__ import annotations

import threading
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True)
class Compte:
    pseudonyme: str         # forme choisie à l'inscription (identifiant de l'apprenant)
    hache: str              # haché scrypt du mot de passe
    cree_le: datetime


@dataclass(frozen=True)
class SessionStockee:
    pseudonyme: str
    cree_le: datetime
    expire_le: datetime
    appareil: str | None = None       # SESSIONS-1 : libellé « navigateur · système » (comptes/sessions.py)
    vue_le: datetime | None = None    # SESSIONS-1 : dernière activité connue


class DepotComptes(Protocol):
    def creer_compte(self, compte: Compte) -> bool:
        """Ajoute le compte ; faux, sans rien écrire, si le pseudonyme (à la casse près) existe déjà."""

    def compte(self, pseudonyme: str) -> Compte | None:
        """Compte de ce pseudonyme, à la casse près ; None s'il n'existe pas."""

    def changer_hache(self, pseudonyme: str, hache: str) -> None: ...

    def ajouter_session(self, empreinte: str, session: SessionStockee) -> None: ...

    def session(self, empreinte: str) -> SessionStockee | None: ...

    def supprimer_session(self, empreinte: str) -> None: ...

    def supprimer_sessions(self, pseudonyme: str, sauf: str | None = None) -> None:
        """Supprime toutes les sessions du compte, sauf celle d'empreinte `sauf` si elle est donnée."""

    def compter_sessions(self, pseudonyme: str, maintenant: datetime) -> int:
        """Nombre de sessions non expirées du compte."""

    def sessions(self, pseudonyme: str) -> list[tuple[str, SessionStockee]]:
        """(empreinte, session) de toutes les sessions du compte, expirées comprises."""

    def marquer_vue(self, empreinte: str, quand: datetime) -> None:
        """Note la dernière activité de la session."""


class DepotComptesMemoire:
    """Comptes et sessions en mémoire (tests, démonstration sans base) : perdus à l'arrêt de l'API."""

    def __init__(self):
        self._verrou = threading.Lock()
        self._comptes: dict[str, Compte] = {}            # clé : pseudonyme en minuscules
        self._sessions: dict[str, SessionStockee] = {}   # clé : empreinte du jeton

    def creer_compte(self, compte: Compte) -> bool:
        with self._verrou:
            cle = compte.pseudonyme.casefold()
            if cle in self._comptes:
                return False
            self._comptes[cle] = compte
            return True

    def compte(self, pseudonyme: str) -> Compte | None:
        with self._verrou:
            return self._comptes.get(pseudonyme.casefold())

    def changer_hache(self, pseudonyme: str, hache: str) -> None:
        with self._verrou:
            c = self._comptes[pseudonyme.casefold()]
            self._comptes[pseudonyme.casefold()] = Compte(c.pseudonyme, hache, c.cree_le)

    def ajouter_session(self, empreinte: str, session: SessionStockee) -> None:
        with self._verrou:
            self._sessions[empreinte] = session

    def session(self, empreinte: str) -> SessionStockee | None:
        with self._verrou:
            return self._sessions.get(empreinte)

    def supprimer_session(self, empreinte: str) -> None:
        with self._verrou:
            self._sessions.pop(empreinte, None)

    def supprimer_sessions(self, pseudonyme: str, sauf: str | None = None) -> None:
        with self._verrou:
            for e in [e for e, s in self._sessions.items() if s.pseudonyme == pseudonyme and e != sauf]:
                del self._sessions[e]

    def compter_sessions(self, pseudonyme: str, maintenant: datetime) -> int:
        with self._verrou:
            return sum(1 for s in self._sessions.values() if s.pseudonyme == pseudonyme and s.expire_le > maintenant)

    def sessions(self, pseudonyme: str) -> list[tuple[str, SessionStockee]]:
        with self._verrou:
            return [(e, s) for e, s in self._sessions.items() if s.pseudonyme == pseudonyme]

    def marquer_vue(self, empreinte: str, quand: datetime) -> None:
        with self._verrou:
            s = self._sessions.get(empreinte)
            if s is not None:
                self._sessions[empreinte] = replace(s, vue_le=quand)
