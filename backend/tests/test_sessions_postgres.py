"""Sessions visibles dans PostgreSQL (SESSIONS-1, 23/12/2026) : mêmes garanties qu'en mémoire.

Vérifié : la migration ajoute appareil et vue_le à une table session_compte qui ne les avait pas (base d'avant le
23/12/2026), une session ancienne reste utilisable et s'affiche « appareil inconnu » ; l'appareil est relu après un
redémarrage ; fermer une session d'un autre appareil la rend inutilisable. Nécessite PFA08_TEST_DSN.
"""
import psycopg

from outils_postgres import base_neuve, client, pytestmark  # noqa: F401  (fixtures importées pour pytest)

MDP = "un-mot-de-passe-solide"
UA_PC = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
UA_TEL = "Mozilla/5.0 (Android 14; Mobile; rv:133.0) Gecko/133.0 Firefox/133.0"


def test_migration_et_fermeture(base_neuve):
    c = client(base_neuve)
    ancienne = c.post("/comptes", json={"pseudonyme": "pg_sess", "mot_de_passe": MDP}).json()["jeton"]
    # Base d'avant SESSIONS-1 : colonnes retirées puis migration rejouée au démarrage suivant.
    with psycopg.connect(base_neuve) as cx:
        cx.execute("ALTER TABLE session_compte DROP COLUMN appareil, DROP COLUMN vue_le")
    from pfa08.api.stockage import StockagePostgres
    StockagePostgres(base_neuve).initialiser()       # comme au démarrage de l'API (api/app.py, PFA08_DSN)
    redemarre = client(base_neuve)
    vieille = {"Authorization": f"Bearer {ancienne}"}
    assert redemarre.get("/moi", headers=vieille).status_code == 200
    tel = redemarre.post("/sessions", json={"pseudonyme": "pg_sess", "mot_de_passe": MDP}, headers={"User-Agent": UA_TEL}).json()
    pc = redemarre.post("/sessions", json={"pseudonyme": "pg_sess", "mot_de_passe": MDP}, headers={"User-Agent": UA_PC}).json()
    entete_pc = {"Authorization": f"Bearer {pc['jeton']}"}
    liste = client(base_neuve).get("/moi/sessions", headers=entete_pc).json()
    assert liste[0]["actuelle"] and liste[0]["appareil"] == "Chrome · Windows"
    assert sorted(str(s["appareil"]) for s in liste[1:]) == ["Firefox · Android", "None"]
    du_tel = next(s for s in liste if s["appareil"] == "Firefox · Android")
    assert redemarre.post(f"/moi/sessions/{du_tel['identifiant']}/fermer", headers=entete_pc).status_code == 204
    assert redemarre.get("/moi", headers={"Authorization": f"Bearer {tel['jeton']}"}).status_code == 401
    assert redemarre.post("/moi/deconnexion-autres", headers=entete_pc).status_code == 204
    assert redemarre.get("/moi", headers=vieille).status_code == 401
    assert [s["actuelle"] for s in redemarre.get("/moi/sessions", headers=entete_pc).json()] == [True]
