"""Corrections vues dans PostgreSQL (sql/migration_corrections.sql) : même contrat que DepotCorrectionsMemoire.

Étape CORR-1 (22/12/2026). Noter deux fois la même correction ne crée pas de doublon (clé primaire).
"""
from __future__ import annotations

from datetime import datetime


class DepotCorrectionsPostgres:
    """Dépôt PostgreSQL ; la table est créée par StockagePostgres.initialiser."""

    def __init__(self, dsn: str):
        import psycopg
        self.psycopg, self.dsn = psycopg, dsn

    def noter(self, apprenant: str, exercice_id: str, quand: datetime) -> None:
        with self.psycopg.connect(self.dsn) as cx:
            cx.execute("INSERT INTO correction_vue VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
                       (apprenant, exercice_id, quand))

    def vues(self, apprenant: str) -> set[str]:
        with self.psycopg.connect(self.dsn) as cx, cx.cursor() as cur:
            cur.execute("SELECT exercice_id FROM correction_vue WHERE apprenant = %s", (apprenant,))
            return {ligne[0] for ligne in cur.fetchall()}
