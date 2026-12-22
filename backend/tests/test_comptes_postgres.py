"""Comptes et sessions dans PostgreSQL (étape UI-1, 22/12/2026) : mêmes garanties qu'en mémoire.

Vérifié : unicité du pseudonyme à la casse près garantie par la base ; sessions persistées (un redémarrage de l'API,
simulé par une seconde application sur la même base, garde la session) ; déconnexion ; contrôle d'accès.
Nécessitent PFA08_TEST_DSN (voir outils_postgres.py).
"""
from outils_postgres import client, dsn, pytestmark  # noqa: F401  (fixtures importées pour pytest)

MDP = "un-mot-de-passe-solide"


def test_unicite_et_session_persistees(dsn):
    c = client(dsn)
    session = c.post("/comptes", json={"pseudonyme": "Pg_Alice", "mot_de_passe": MDP}).json()
    assert c.post("/comptes", json={"pseudonyme": "pg_alice", "mot_de_passe": MDP}).status_code == 409
    entete = {"Authorization": f"Bearer {session['jeton']}"}
    redemarre = client(dsn)                                   # nouvelle application, même base
    assert redemarre.get("/moi", headers=entete).json()["pseudonyme"] == "Pg_Alice"
    assert redemarre.get("/etat/Pg_Alice").status_code == 401
    assert redemarre.get("/etat/Pg_Alice", headers=entete).status_code == 200
    assert redemarre.post("/sessions/deconnexion", headers=entete).status_code == 204
    assert c.get("/moi", headers=entete).status_code == 401


def test_jeton_et_mot_de_passe_absents_de_la_base(dsn):
    import psycopg
    c = client(dsn)
    session = c.post("/comptes", json={"pseudonyme": "pg_bob", "mot_de_passe": MDP}).json()
    with psycopg.connect(dsn) as cx:
        contenu = str(cx.execute("SELECT * FROM compte WHERE pseudonyme = 'pg_bob'").fetchall()) + \
                  str(cx.execute("SELECT * FROM session_compte WHERE pseudonyme = 'pg_bob'").fetchall())
    assert MDP not in contenu and session["jeton"] not in contenu
