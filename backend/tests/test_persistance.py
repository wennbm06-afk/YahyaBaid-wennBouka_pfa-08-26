"""Tests de bout en bout avec PostgreSQL (recommandation R9 de l'expertise S4).

Nécessitent un serveur : PFA08_TEST_DSN=postgresql://user@hôte:port/postgres (base d'administration).
Une base neuve est créée pour la session de tests puis supprimée. Sans cette variable, les tests sont ignorés.
Lancement local clé en main (depuis la racine du dépôt) : bash backend/scripts/pg_local.sh
S8, étape A3 (16/12/2026) : le test de migration reçoit sa propre base (il échouait en suite complète, la base du
module contenant déjà une ligne P2) ; ajout des tests de migration répétée, de soumissions concurrentes identiques
et distinctes, de reprise après coupure des connexions et d'annulation après échec partiel.
"""
import threading
import uuid

import pytest

from outils_postgres import BONNE, FAUSSE, base_neuve, client, compter, dsn, pytestmark, soumettre  # noqa: F401

def test_initialisation_idempotente(dsn):
    from pfa08.api.stockage import StockagePostgres
    StockagePostgres(dsn).initialiser()                      # deuxième passage : aucune erreur, aucun doublon
    from pfa08.tuteur.banque import charger_banque_demonstrateur
    # Toute la banque du démonstrateur est chargée (6 exercices jusqu'au 13/12/2026, 45 avec banque_v1.yaml).
    assert compter(dsn, "competence") == 20 and compter(dsn, "prerequis") == 32
    from pfa08.tuteur.variantes import charger_variantes_demonstrateur
    banque = charger_banque_demonstrateur()                  # VAR-1 (22/12) : les variantes sont aussi chargées
    variantes = charger_variantes_demonstrateur({e["id"]: e for e in banque})
    assert compter(dsn, "exercice") == len(banque) + len(variantes)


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


def test_migration_s6_convertit_une_base_s5(base_neuve):
    """Une base créée en S5 (contrainte R0-R2, lignes 'R2') est convertie par initialiser() : P2, et R2 refusé.

    Base réservée (16/12/2026) : remettre la contrainte S5 échoue si la table contient déjà une ligne P2.
    """
    dsn = base_neuve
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
