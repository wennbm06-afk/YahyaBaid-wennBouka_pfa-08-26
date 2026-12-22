"""Corrections vues dans PostgreSQL (CORR-1, 22/12/2026) : persistées (une seconde application sur la même base
refuse encore de compter l'exercice corrigé). Nécessite PFA08_TEST_DSN (voir outils_postgres.py).
"""
from outils_postgres import client, dsn, pytestmark  # noqa: F401  (fixtures importées pour pytest)

from pfa08.tuteur.banque import charger_banque_demonstrateur

EX = {e["id"]: e for e in charger_banque_demonstrateur()}["EX-C01-01"]


def test_correction_vue_persistee(dsn):
    c = client(dsn)
    assert c.post("/corrections", json={"apprenant_id": "pg-corr", "exercice_id": EX["id"]}).status_code == 200
    redemarre = client(dsn)
    r = redemarre.post("/interactions", json={"apprenant_id": "pg-corr", "exercice_id": EX["id"], "code": EX["solution"]})
    assert r.status_code == 409
