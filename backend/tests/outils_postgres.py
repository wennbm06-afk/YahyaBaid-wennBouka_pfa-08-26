"""Outils communs aux tests PostgreSQL (test_persistance.py, test_persistance_s8.py).

Rôle : bases de test (une partagée par module, une réservée par test), client de l'API branché sur PostgreSQL,
décomptes et soumission d'une réponse. Séparé le 16/12/2026 (S8, étape A3), quand les tests ajoutés auraient
porté test_persistance.py à près de 300 lignes.
18/12/2026 : `soumettre` rejoue la même requête après un incident technique du poste (rejeu_incident.py) ; les
tests qui provoquent un incident passent rejouer_incidents=False. Sans PFA08_TEST_DSN, les tests qui importent `pytestmark`
sont ignorés.
"""
import os
import uuid

import pytest

DSN_ADMIN = os.environ.get("PFA08_TEST_DSN")
pytestmark = pytest.mark.skipif(not DSN_ADMIN, reason="PFA08_TEST_DSN non défini (pas de serveur PostgreSQL)")

BONNE = 'def signe(n):\n    if n > 0:\n        return "positif"\n    elif n < 0:\n        return "negatif"\n    return "nul"'
FAUSSE = "def signe(n):\n    return 1"


def _creer_base() -> tuple[str, str]:
    """Crée et initialise une base neuve ; renvoie (nom, chaîne de connexion)."""
    import psycopg
    import psycopg.conninfo
    nom = f"pfa08_test_{uuid.uuid4().hex[:8]}"
    with psycopg.connect(DSN_ADMIN, autocommit=True) as cx:
        cx.execute(f"CREATE DATABASE {nom}")
    base = psycopg.conninfo.make_conninfo(DSN_ADMIN, dbname=nom)
    from pfa08.api.stockage import StockagePostgres
    StockagePostgres(base).initialiser()
    return nom, base


def _supprimer_base(nom: str) -> None:
    import psycopg
    with psycopg.connect(DSN_ADMIN, autocommit=True) as cx:
        cx.execute(f"DROP DATABASE {nom} WITH (FORCE)")


@pytest.fixture(scope="module")
def dsn():
    """Base partagée par les tests du module (chacun y utilise son propre apprenant)."""
    nom, base = _creer_base()
    yield base
    _supprimer_base(nom)


@pytest.fixture
def base_neuve():
    """Base réservée à un seul test : pour ceux qui modifient le schéma ou dépendent du contenu de toute une table."""
    nom, base = _creer_base()
    yield base
    _supprimer_base(nom)


def client(dsn, lever_erreurs=True):
    from fastapi.testclient import TestClient
    from pfa08.api.app import creer_app
    from pfa08.api.stockage import StockagePostgres
    return TestClient(creer_app(StockagePostgres(dsn)), raise_server_exceptions=lever_erreurs)


def compter(dsn, table, apprenant=None):
    import psycopg
    from pfa08.api.stockage import uuid_apprenant
    with psycopg.connect(dsn) as cx:
        if apprenant:
            return cx.execute(f"SELECT count(*) FROM {table} WHERE apprenant_id=%s", (uuid_apprenant(apprenant),)).fetchone()[0]
        return cx.execute(f"SELECT count(*) FROM {table}").fetchone()[0]


def soumettre(c, apprenant, code, requete_id=None, exercice="EX-C05-01", rejouer_incidents=True):
    """Soumet une réponse par l'API ; renvoie le corps JSON (statut 200 exigé).

    rejouer_incidents : si vrai, un incident technique du poste est suivi d'un rejeu contrôlé (rejeu_incident.py) ;
    si faux, la première réponse est renvoyée telle quelle.
    """
    from rejeu_incident import poster_stable
    corps = {"apprenant_id": apprenant, "exercice_id": exercice, "code": code}
    if requete_id:
        corps["requete_id"] = str(requete_id)
    r = poster_stable(c, corps, rejouer_incidents)
    assert r.status_code == 200, r.text
    return r.json()
