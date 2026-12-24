"""Comptes et sessions dans PostgreSQL (sql/migration_comptes.sql) : même contrat que DepotComptesMemoire.

Étape UI-1 (22/12/2026). L'unicité du pseudonyme à la casse près est garantie par la base (index unique sur
lower(pseudonyme)) : deux inscriptions simultanées du même nom ne peuvent pas réussir toutes les deux.
SESSIONS-1 (23/12/2026) : colonnes appareil et vue_le (sql/migration_sessions.sql), liste des sessions d'un compte.
"""
from __future__ import annotations

from datetime import datetime

from pfa08.comptes.depot import Compte, SessionStockee


class DepotComptesPostgres:
    """Dépôt PostgreSQL ; les tables sont créées par StockagePostgres.initialiser."""

    def __init__(self, dsn: str):
        import psycopg
        self.psycopg, self.dsn = psycopg, dsn

    def _cx(self):
        return self.psycopg.connect(self.dsn)

    def creer_compte(self, compte: Compte) -> bool:
        with self._cx() as cx, cx.cursor() as cur:
            cur.execute("INSERT INTO compte VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
                        (compte.pseudonyme, compte.hache, compte.cree_le))
            return cur.rowcount == 1

    def compte(self, pseudonyme: str) -> Compte | None:
        with self._cx() as cx, cx.cursor() as cur:
            cur.execute("SELECT pseudonyme, hache, cree_le FROM compte WHERE lower(pseudonyme) = lower(%s)", (pseudonyme,))
            ligne = cur.fetchone()
        return Compte(*ligne) if ligne else None

    def changer_hache(self, pseudonyme: str, hache: str) -> None:
        with self._cx() as cx:
            cx.execute("UPDATE compte SET hache = %s WHERE lower(pseudonyme) = lower(%s)", (hache, pseudonyme))

    def ajouter_session(self, empreinte: str, session: SessionStockee) -> None:
        with self._cx() as cx:
            cx.execute("INSERT INTO session_compte (empreinte, pseudonyme, cree_le, expire_le, appareil, vue_le) "
                       "VALUES (%s, %s, %s, %s, %s, %s)",
                       (empreinte, session.pseudonyme, session.cree_le, session.expire_le, session.appareil, session.vue_le))

    def session(self, empreinte: str) -> SessionStockee | None:
        with self._cx() as cx, cx.cursor() as cur:
            cur.execute("SELECT pseudonyme, cree_le, expire_le, appareil, vue_le FROM session_compte WHERE empreinte = %s",
                        (empreinte,))
            ligne = cur.fetchone()
        return SessionStockee(*ligne) if ligne else None

    def supprimer_session(self, empreinte: str) -> None:
        with self._cx() as cx:
            cx.execute("DELETE FROM session_compte WHERE empreinte = %s", (empreinte,))

    def supprimer_sessions(self, pseudonyme: str, sauf: str | None = None) -> None:
        with self._cx() as cx:
            cx.execute("DELETE FROM session_compte WHERE pseudonyme = %s AND empreinte IS DISTINCT FROM %s",
                       (pseudonyme, sauf))

    def compter_sessions(self, pseudonyme: str, maintenant: datetime) -> int:
        with self._cx() as cx, cx.cursor() as cur:
            cur.execute("SELECT count(*) FROM session_compte WHERE pseudonyme = %s AND expire_le > %s",
                        (pseudonyme, maintenant))
            return cur.fetchone()[0]

    def sessions(self, pseudonyme: str) -> list[tuple[str, SessionStockee]]:
        with self._cx() as cx, cx.cursor() as cur:
            cur.execute("SELECT empreinte, pseudonyme, cree_le, expire_le, appareil, vue_le FROM session_compte "
                        "WHERE pseudonyme = %s", (pseudonyme,))
            return [(e, SessionStockee(*reste)) for e, *reste in cur.fetchall()]

    def marquer_vue(self, empreinte: str, quand: datetime) -> None:
        with self._cx() as cx:
            cx.execute("UPDATE session_compte SET vue_le = %s WHERE empreinte = %s", (quand, empreinte))
