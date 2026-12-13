"""Tests de bout en bout avec PostgreSQL (recommandation R9 de l'expertise S4).

Nécessitent un serveur : PFA08_TEST_DSN=postgresql://user@hôte:port/postgres (base d'administration).
Une base neuve est créée pour la session de tests puis supprimée. Sans cette variable, les tests sont ignorés.
Lancement local clé en main (depuis la racine du dépôt) : bash backend/scripts/pg_local.sh
"""
import os
import threading
import uuid

import pytest

DSN_ADMIN = os.environ.get("PFA08_TEST_DSN")
pytestmark = pytest.mark.skipif(not DSN_ADMIN, reason="PFA08_TEST_DSN non défini (pas de serveur PostgreSQL)")

BONNE = 'def signe(n):\n    if n > 0:\n        return "positif"\n    elif n < 0:\n        return "negatif"\n    return "nul"'
FAUSSE = "def signe(n):\n    return 1"


@pytest.fixture(scope="module")
def dsn():
    import psycopg
    import psycopg.conninfo
    nom = f"pfa08_test_{uuid.uuid4().hex[:8]}"
    with psycopg.connect(DSN_ADMIN, autocommit=True) as cx:
        cx.execute(f"CREATE DATABASE {nom}")
    base = psycopg.conninfo.make_conninfo(DSN_ADMIN, dbname=nom)
    from pfa08.api.stockage import StockagePostgres
    StockagePostgres(base).initialiser()
    yield base
    with psycopg.connect(DSN_ADMIN, autocommit=True) as cx:
        cx.execute(f"DROP DATABASE {nom} WITH (FORCE)")


def client(dsn):
    from fastapi.testclient import TestClient
    from pfa08.api.app import creer_app
    from pfa08.api.stockage import StockagePostgres
    return TestClient(creer_app(StockagePostgres(dsn)))


def compter(dsn, table, apprenant=None):
    import psycopg
    from pfa08.api.stockage import uuid_apprenant
    with psycopg.connect(dsn) as cx:
        if apprenant:
            return cx.execute(f"SELECT count(*) FROM {table} WHERE apprenant_id=%s", (uuid_apprenant(apprenant),)).fetchone()[0]
        return cx.execute(f"SELECT count(*) FROM {table}").fetchone()[0]


def soumettre(c, apprenant, code, requete_id=None):
    corps = {"apprenant_id": apprenant, "exercice_id": "EX-C05-01", "code": code}
    if requete_id:
        corps["requete_id"] = str(requete_id)
    r = c.post("/interactions", json=corps)
    assert r.status_code == 200, r.text
    return r.json()


def test_initialisation_idempotente(dsn):
    from pfa08.api.stockage import StockagePostgres
    StockagePostgres(dsn).initialiser()                      # deuxième passage : aucune erreur, aucun doublon
    from pfa08.tuteur.banque import charger_banque_demonstrateur
    # Toute la banque du démonstrateur est chargée (6 exercices jusqu'au 13/12/2026, 45 avec banque_v1.yaml).
    assert compter(dsn, "competence") == 20 and compter(dsn, "prerequis") == 32
    assert compter(dsn, "exercice") == len(charger_banque_demonstrateur())


def test_reprise_apres_redemarrage(dsn):
    a = "reprise"
    c1 = client(dsn)
    soumettre(c1, a, BONNE)
    r2 = soumettre(c1, a, FAUSSE)
    del c1                                                    # « redémarrage » : nouvelle application, nouvelle connexion
    c2 = client(dsn)
    etat = c2.get(f"/etat/{a}").json()
    assert etat["maitrise"]["C05"] == pytest.approx(r2["maitrise"]["l_prior_suivant"])
    assert [ok for _, ok in etat["historique"]] == [True, False]
    r3 = soumettre(c2, a, BONNE)
    L = r2["maitrise"]["l_prior_suivant"]
    assert r3["maitrise"]["p_predite"] == pytest.approx(L * 0.9 + (1 - L) * 0.15)   # repart bien de l'état stocké


def test_requete_rejouee_comptee_une_seule_fois(dsn):
    a, rid = "idempotence", uuid.uuid4()
    c = client(dsn)
    r1 = soumettre(c, a, BONNE, rid)
    r2 = soumettre(c, a, BONNE, rid)
    assert r1 == r2
    assert compter(dsn, "interaction", a) == 1 and compter(dsn, "etat_maitrise", a) == 1


def test_soumissions_simultanees_sans_mise_a_jour_perdue(dsn):
    a = "concurrence"
    c = client(dsn)
    resultats = []
    fils = [threading.Thread(target=lambda: resultats.append(soumettre(c, a, BONNE))) for _ in range(6)]
    for f in fils:
        f.start()
    for f in fils:
        f.join()
    chaine = sorted(resultats, key=lambda r: r["interaction_id"])
    L = 0.2
    for r in chaine:                                          # chaque prior est le prior_suivant du précédent
        assert r["maitrise"]["p_predite"] == pytest.approx(L * 0.9 + (1 - L) * 0.15)
        L = r["maitrise"]["l_prior_suivant"]
    assert compter(dsn, "etat_maitrise", a) == 6


def test_exercice_inconnu_n_ecrit_rien(dsn):
    c = client(dsn)
    avant = compter(dsn, "interaction")
    assert c.post("/interactions", json={"apprenant_id": "x", "exercice_id": "INCONNU", "code": ""}).status_code == 404
    assert compter(dsn, "interaction") == avant


def test_recommandation_persistee_avec_justification(dsn):
    a = "reco"
    c = client(dsn)
    soumettre(c, a, BONNE)
    r = c.get(f"/recommandations/{a}?politique=P2").json()
    assert r["statut"] == "ok" and r["exercice_id"] != "EX-C05-01" and "preparation" in r["justification"]
    assert compter(dsn, "recommandation", a) == 1 and r["politique"] == "P2"


def test_migration_s6_convertit_une_base_s5(dsn):
    """Une base créée en S5 (contrainte R0-R2, lignes 'R2') est convertie par initialiser() : P2, et R2 refusé."""
    import psycopg
    from pfa08.api.stockage import StockagePostgres, uuid_apprenant
    a = "migration"
    soumettre(client(dsn), a, BONNE)                          # crée l'apprenant
    with psycopg.connect(dsn) as cx:                          # remet la table dans son état S5
        cx.execute("ALTER TABLE recommandation DROP CONSTRAINT recommandation_politique_check")
        cx.execute("ALTER TABLE recommandation ADD CONSTRAINT recommandation_politique_check "
                   "CHECK (politique IN ('R0','R1','R2'))")
        cx.execute("INSERT INTO recommandation (apprenant_id, exercice_id, politique, score, justification) "
                   "VALUES (%s, 'EX-C05-01', 'R2', 0.5, '{}')", (uuid_apprenant(a),))
    StockagePostgres(dsn).initialiser()
    with psycopg.connect(dsn) as cx:
        assert cx.execute("SELECT politique FROM recommandation WHERE apprenant_id=%s",
                          (uuid_apprenant(a),)).fetchall() == [("P2",)]
        with pytest.raises(psycopg.errors.CheckViolation):
            cx.execute("INSERT INTO recommandation (apprenant_id, exercice_id, politique, score, justification) "
                       "VALUES (%s, 'EX-C05-01', 'R2', 0.5, '{}')", (uuid_apprenant(a),))
