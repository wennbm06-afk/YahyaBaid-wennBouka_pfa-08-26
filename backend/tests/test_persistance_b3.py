"""Tests PostgreSQL de l'intégrité de l'état et de l'API (S8, étape B3, 17/12/2026).

  (a) chaque ligne de etat_maitrise porte sa version (requete_id de l'interaction, empreinte BKT, verdict
      cohérent avec la correction, version du correcteur) ;
  (b) migration : une base sans colonnes de version les reçoit ; les lignes d'avant gardent NULL et restent
      lisibles (rejeu d'une ancienne requête : version absente, rien d'inventé) ;
  (c) l'aperçu ne modifie rien : contenu de toutes les tables et valeur de toutes les séquences comparés avant
      et après 30 appels successifs et 40 appels simultanés (8 fils), toutes politiques, avec et sans objectif ;
  (d) POST /recommandations : 8 émissions identiques simultanées = une seule ligne recommandation, une seule
      émission, 8 réponses identiques ; autre demande sous le même identifiant = 409 ; erreur = rien d'écrit.
L'atomicité interaction + état est déjà prouvée par test_persistance_s8.py (e) et l'unicité de la transition
pour un même identifiant par (b) de ce même fichier. Nécessitent PFA08_TEST_DSN (outils_postgres.py).
"""
import threading
import uuid

from outils_postgres import BONNE, FAUSSE, base_neuve, client, compter, dsn, pytestmark, soumettre  # noqa: F401

POLITIQUES = ("P0", "P1", "P2")


def _photo(base: str) -> dict:
    """Empreinte du contenu de chaque table publique et valeur de chaque séquence."""
    import psycopg
    with psycopg.connect(base) as cx:
        tables = [r[0] for r in cx.execute("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY 1")]
        photo = {t: cx.execute(f"SELECT count(*), md5(coalesce(string_agg(x::text, '|' ORDER BY x::text), '')) "
                               f"FROM {t} x").fetchone() for t in tables}
        photo["sequences"] = cx.execute("SELECT sequencename, last_value FROM pg_sequences "
                                        "WHERE schemaname='public' ORDER BY 1").fetchall()
    return photo


def test_etats_versionnes(dsn):
    import psycopg
    from pfa08.api.stockage import uuid_apprenant
    c = client(dsn)
    soumettre(c, "pg_b3_a", BONNE)
    soumettre(c, "pg_b3_a", FAUSSE)
    config = c.app.state.tuteur.config_bkt
    with psycopg.connect(dsn) as cx:
        lignes = cx.execute("""SELECT e.requete_id = i.requete_id, e.config_bkt, e.verdict, i.correct, e.version_correcteur
                               FROM etat_maitrise e JOIN interaction i USING (interaction_id)
                               WHERE e.apprenant_id=%s ORDER BY interaction_id""", (uuid_apprenant("pg_b3_a"),)).fetchall()
    assert lignes == [(True, config, "correct", True, "correcteur-v2"), (True, config, "incorrect", False, "correcteur-v2")]


def test_migration_des_versions(base_neuve):
    import psycopg
    from pfa08.api.stockage import StockagePostgres
    c = client(base_neuve)
    rid = uuid.uuid4()
    soumettre(c, "pg_b3_b", BONNE, rid)
    with psycopg.connect(base_neuve) as cx:         # retour à une base v4 : colonnes de version absentes
        for col in ("requete_id", "config_bkt", "verdict", "version_correcteur"):
            cx.execute(f"ALTER TABLE etat_maitrise DROP COLUMN {col}")
    StockagePostgres(base_neuve).initialiser()
    StockagePostgres(base_neuve).initialiser()      # idempotente
    with psycopg.connect(base_neuve) as cx:
        assert cx.execute("SELECT config_bkt, verdict FROM etat_maitrise").fetchall() == [(None, None)]
    d = soumettre(client(base_neuve), "pg_b3_b", BONNE, rid)     # rejeu de l'ancienne requête
    assert d["maitrise"]["config_bkt"] is None and d["maitrise"]["version_correcteur"] is None
    assert soumettre(client(base_neuve), "pg_b3_b", BONNE)["maitrise"]["config_bkt"] is not None


def test_apercu_sans_effet(base_neuve):
    c = client(base_neuve)
    for code in (BONNE, FAUSSE, BONNE):
        soumettre(c, "pg_b3_c", code)
    assert c.post("/recommandations", json={"apprenant_id": "pg_b3_c", "emission_id": str(uuid.uuid4())}).status_code == 200
    avant = _photo(base_neuve)
    for _ in range(5):
        for politique in POLITIQUES:
            for params in ({"politique": politique}, {"politique": politique, "objectif": "C07"}):
                assert c.get("/recommandations/pg_b3_c/apercu", params=params).status_code == 200
    erreurs = []

    def lire():
        try:
            for politique in POLITIQUES:
                for params in ({"politique": politique}, {"politique": politique, "objectif": "C07"}):
                    if c.get("/recommandations/pg_b3_c/apercu", params=params).status_code != 200:
                        erreurs.append(params)
        except Exception as e:
            erreurs.append(e)
    fils = [threading.Thread(target=lire) for _ in range(8)]
    for f in fils:
        f.start()
    for f in fils:
        f.join()
    assert erreurs == [] and _photo(base_neuve) == avant


def test_emission_idempotente_simultanee(base_neuve):
    c = client(base_neuve)
    corps = {"apprenant_id": "pg_b3_d", "politique": "P2", "emission_id": str(uuid.uuid4())}
    reponses = []

    def emettre():
        reponses.append(c.post("/recommandations", json=corps).json())
    fils = [threading.Thread(target=emettre) for _ in range(8)]
    for f in fils:
        f.start()
    for f in fils:
        f.join()
    assert len(reponses) == 8 and all(r == reponses[0] for r in reponses) and reponses[0]["exercice_id"]
    assert compter(base_neuve, "recommandation") == 1 and compter(base_neuve, "emission_recommandation") == 1
    assert c.post("/recommandations", json={**corps, "objectif": "C07"}).status_code == 409
    avant = _photo(base_neuve)
    assert c.post("/recommandations", json={"apprenant_id": "pg_b3_d", "objectif": "C99",
                                            "emission_id": str(uuid.uuid4())}).status_code == 404
    assert _photo(base_neuve) == avant
