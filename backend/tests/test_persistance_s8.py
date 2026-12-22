"""Tests PostgreSQL ajoutés en S8, étape A3 (16/12/2026), après accord du binôme sur la liste proposée.

  (a) migration appliquée plusieurs fois : résultat stable, aucune ligne modifiée par un passage de plus ;
  (b) soumissions identiques simultanées (même requete_id) : une seule interaction, réponses identiques ;
  (c) soumissions distinctes simultanées (2 apprenants x 2 compétences) : aucune mise à jour perdue ;
  (d) reprise après coupure de toutes les connexions côté serveur, dont une qui détenait le verrou ;
  (e) annulation après échec partiel : une panne après l'écriture de l'interaction n'en laisse aucune trace.
Les suites de référence sont obtenues en rejouant les mêmes réponses une à une pour un autre apprenant : le
test ne recopie aucun paramètre BKT. Nécessitent PFA08_TEST_DSN (voir outils_postgres.py).
"""
import threading
import uuid

import pytest

from outils_postgres import (  # noqa: F401  (fixtures importées pour pytest)
    BONNE, DSN_ADMIN, FAUSSE, base_neuve, client, compter, dsn, pytestmark, soumettre,
)

CHAMPS_BKT = ("p_predite", "l_posterior", "l_prior_suivant")
EXERCICES = {"C05": ("EX-C05-01", BONNE)}          # complété avec EX-C07-01 et sa solution de référence


def solution(exercice_id: str) -> str:
    from pfa08.tuteur.banque import charger_banque_demonstrateur
    return next(e["solution"] for e in charger_banque_demonstrateur() if e["id"] == exercice_id)


def bkt(resultat: dict) -> tuple[float, ...]:
    return tuple(resultat["maitrise"][k] for k in CHAMPS_BKT)


def plat(suite: list[tuple[float, ...]]) -> list[float]:
    """Suite aplatie : pytest.approx ne compare pas les listes de tuples."""
    return [x for etape in suite for x in etape]


def reference(c, apprenant: str, reponses: list[tuple[str, str]]) -> list[tuple[float, ...]]:
    """Suite BKT obtenue en soumettant les réponses une à une, sans concurrence."""
    return [bkt(soumettre(c, apprenant, code, exercice=ex)) for ex, code in reponses]


# ---------- (a)
def test_migration_appliquee_plusieurs_fois(base_neuve):
    import psycopg
    from pfa08.api.stockage import StockagePostgres, uuid_apprenant
    from pfa08.tuteur.banque import charger_banque_demonstrateur
    a = "migration_repetee"
    soumettre(client(base_neuve), a, BONNE)
    with psycopg.connect(base_neuve) as cx:                   # état S5 : contrainte R0-R2 et lignes R0, R1, R2
        cx.execute("ALTER TABLE recommandation DROP CONSTRAINT recommandation_politique_check")
        cx.execute("ALTER TABLE recommandation ADD CONSTRAINT recommandation_politique_check "
                   "CHECK (politique IN ('R0','R1','R2'))")
        for p in ("R0", "R1", "R2"):
            cx.execute("INSERT INTO recommandation (apprenant_id, exercice_id, politique, score, justification) "
                       "VALUES (%s, 'EX-C05-01', %s, 0.5, '{}')", (uuid_apprenant(a), p))
    for _ in range(3):
        StockagePostgres(base_neuve).initialiser()
    lecture = "SELECT recommandation_id, xmin::text, politique FROM recommandation ORDER BY recommandation_id"
    with psycopg.connect(base_neuve) as cx:
        avant = cx.execute(lecture).fetchall()
        contraintes = cx.execute("SELECT pg_get_constraintdef(oid) FROM pg_constraint "
                                 "WHERE conname = 'recommandation_politique_check'").fetchall()
    assert [p for _, _, p in avant] == ["P0", "P1", "P2"]
    assert len(contraintes) == 1 and "P0" in contraintes[0][0] and "R0" not in contraintes[0][0]
    assert compter(base_neuve, "competence") == 20 and compter(base_neuve, "prerequis") == 32
    from pfa08.tuteur.variantes import charger_variantes_demonstrateur
    banque = charger_banque_demonstrateur()                  # VAR-1 (22/12) : banque et variantes, sans doublon
    variantes = charger_variantes_demonstrateur({e["id"]: e for e in banque})
    assert compter(base_neuve, "exercice") == len(banque) + len(variantes)
    assert compter(base_neuve, "interaction") == 1
    StockagePostgres(base_neuve).initialiser()                # passage de plus sur une base déjà migrée
    with psycopg.connect(base_neuve) as cx:
        assert cx.execute(lecture).fetchall() == avant        # même xmin : aucune ligne réécrite


# ---------- (b)
def test_soumissions_identiques_simultanees(dsn):
    a, rid = "concurrence_identique", uuid.uuid4()
    c = client(dsn)
    resultats = []
    fils = [threading.Thread(target=lambda: resultats.append(soumettre(c, a, BONNE, rid))) for _ in range(6)]
    for f in fils:
        f.start()
    for f in fils:
        f.join()
    assert len(resultats) == 6 and all(r == resultats[0] for r in resultats)
    assert compter(dsn, "interaction", a) == 1 and compter(dsn, "etat_maitrise", a) == 1


# ---------- (c)
def test_soumissions_distinctes_simultanees(dsn):
    exercices = {**EXERCICES, "C07": ("EX-C07-01", solution("EX-C07-01"))}
    c = client(dsn)
    attendu = {comp: reference(c, f"ref_{comp}", [(ex, code)] * 3) for comp, (ex, code) in exercices.items()}
    apprenants = ("concurrence_a", "concurrence_b")
    resultats: list[tuple[str, str, dict]] = []
    verrou = threading.Lock()

    def envoyer(apprenant, comp):
        ex, code = exercices[comp]
        r = soumettre(c, apprenant, code, exercice=ex)
        with verrou:
            resultats.append((apprenant, comp, r))

    fils = [threading.Thread(target=envoyer, args=(a, comp)) for a in apprenants for comp in exercices for _ in range(3)]
    for f in fils:
        f.start()
    for f in fils:
        f.join()
    for a in apprenants:
        for comp in exercices:
            chaine = sorted((r for x, k, r in resultats if (x, k) == (a, comp)), key=lambda r: r["interaction_id"])
            assert plat([bkt(r) for r in chaine]) == pytest.approx(plat(attendu[comp])), (a, comp)
        assert compter(dsn, "interaction", a) == 6 and compter(dsn, "etat_maitrise", a) == 6


# ---------- (d)
def test_reprise_apres_coupure_des_connexions(dsn):
    import psycopg
    import psycopg.conninfo
    from pfa08.api.stockage import uuid_apprenant
    a = "coupure"
    c1 = client(dsn)
    attendu = reference(c1, "coupure_ref", [("EX-C05-01", BONNE), ("EX-C05-01", FAUSSE)])
    premier = soumettre(c1, a, BONNE)
    # Une connexion détient le verrou (apprenant, C05) dans une transaction ouverte au moment de la coupure.
    bloquante = psycopg.connect(dsn)
    bloquante.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (f"{uuid_apprenant(a)}:C05",))
    nom = psycopg.conninfo.conninfo_to_dict(dsn)["dbname"]
    with psycopg.connect(DSN_ADMIN, autocommit=True) as admin:
        coupees = admin.execute("SELECT count(pg_terminate_backend(pid)) FROM pg_stat_activity "
                                "WHERE datname = %s AND pid <> pg_backend_pid()", (nom,)).fetchone()[0]
    assert coupees >= 1
    with pytest.raises(psycopg.OperationalError):
        bloquante.execute("SELECT 1")
    bloquante.close()
    c2 = client(dsn)                                          # nouvelle application, nouvelles connexions
    etat = c2.get(f"/etat/{a}").json()
    assert etat["maitrise"]["C05"] == pytest.approx(premier["maitrise"]["l_prior_suivant"])
    assert [ok for _, ok in etat["historique"]] == [True]
    suite = []
    f = threading.Thread(target=lambda: suite.append(soumettre(c2, a, FAUSSE)))
    f.start()
    f.join(timeout=30)                                        # le verrou de la connexion coupée doit être libéré
    assert not f.is_alive() and len(suite) == 1, "soumission bloquée après la coupure"
    assert plat([bkt(premier), bkt(suite[0])]) == pytest.approx(plat(attendu))


# ---------- (e)
def test_annulation_apres_echec_partiel(base_neuve):
    import psycopg
    a, rid = "annulation", uuid.uuid4()
    c = client(base_neuve, lever_erreurs=False)
    attendu = reference(c, "annulation_ref", [("EX-C05-01", BONNE), ("EX-C05-01", BONNE)])
    premier = soumettre(c, a, BONNE)
    etat_avant = c.get(f"/etat/{a}").json()
    # Panne simulée APRÈS l'insertion de l'interaction : l'insertion de l'état échoue.
    with psycopg.connect(base_neuve) as cx:
        cx.execute("CREATE FUNCTION panne_simulee() RETURNS trigger LANGUAGE plpgsql AS "
                   "$$ BEGIN RAISE EXCEPTION 'panne simulée (test)'; END $$")
        cx.execute("CREATE TRIGGER panne BEFORE INSERT ON etat_maitrise FOR EACH ROW EXECUTE FUNCTION panne_simulee()")
    r = c.post("/interactions", json={"apprenant_id": a, "exercice_id": "EX-C05-01", "code": BONNE,
                                      "requete_id": str(rid)})
    assert r.status_code == 500
    assert compter(base_neuve, "interaction", a) == 1 and compter(base_neuve, "etat_maitrise", a) == 1
    with psycopg.connect(base_neuve) as cx:
        assert cx.execute("SELECT count(*) FROM interaction WHERE requete_id = %s", (rid,)).fetchone()[0] == 0
        cx.execute("DROP TRIGGER panne ON etat_maitrise")
    assert c.get(f"/etat/{a}").json() == etat_avant
    rejouee = soumettre(c, a, BONNE, rid)                     # même requête, une fois la panne levée
    assert plat([bkt(premier), bkt(rejouee)]) == pytest.approx(plat(attendu))
    assert compter(base_neuve, "interaction", a) == 2
