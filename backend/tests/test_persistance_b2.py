"""Tests PostgreSQL des incidents de correction (S8, étape B2, 16/12/2026).

  (a) un incident ajoute une ligne horodatée à incident_correction, et aucune à interaction ni à etat_maitrise ;
  (b) rejeu contrôlé : après deux incidents, la même requête (même code) est comptée une seule fois ; un autre
      code sous le même identifiant est refusé (409) ; une base v3 reçoit la table au démarrage (initialiser).
L'incident est provoqué en remplaçant l'exécution (monkeypatch). Nécessitent PFA08_TEST_DSN (outils_postgres.py).
"""
import uuid

from outils_postgres import BONNE, base_neuve, client, compter, dsn, pytestmark, soumettre  # noqa: F401

from pfa08.domain_model.sandbox import ResultatExecution


def _incident(*a, **k):
    return ResultatExecution(False, "incident_technique", "", "provoqué par le test")


def test_incident_enregistre_sans_mise_a_jour(dsn, monkeypatch):
    import psycopg
    from pfa08.api.stockage import uuid_apprenant
    c = client(dsn)
    monkeypatch.setattr("pfa08.tuteur.service.executer", _incident)
    d = soumettre(c, "pg_b2_a", BONNE, rejouer_incidents=False)
    assert d["verdict"] == "incident_technique" and d["maitrise"] is None
    assert compter(dsn, "interaction", "pg_b2_a") == 0 and compter(dsn, "etat_maitrise", "pg_b2_a") == 0
    with psycopg.connect(dsn) as cx:
        lignes = cx.execute("SELECT verdict, detail, version_correcteur, horodatage, reponse FROM incident_correction "
                            "WHERE apprenant_id=%s", (uuid_apprenant("pg_b2_a"),)).fetchall()
    assert len(lignes) == 1
    verdict, detail, version, horodatage, reponse = lignes[0]
    assert (verdict, detail, version, reponse) == ("incident_technique", "provoqué par le test", "correcteur-v2", BONNE)
    assert horodatage is not None and horodatage.tzinfo is not None


def test_rejeu_controle(base_neuve, monkeypatch):
    from pfa08.api.stockage import StockagePostgres
    StockagePostgres(base_neuve).initialiser()                     # deuxième passage : table déjà là, sans erreur
    c = client(base_neuve)
    rid = uuid.uuid4()
    monkeypatch.setattr("pfa08.tuteur.service.executer", _incident)
    soumettre(c, "pg_b2_b", BONNE, rid, rejouer_incidents=False)
    soumettre(c, "pg_b2_b", BONNE, rid, rejouer_incidents=False)
    refus = c.post("/interactions", json={"apprenant_id": "pg_b2_b", "exercice_id": "EX-C05-01", "code": "x = 1",
                                          "requete_id": str(rid)})
    assert refus.status_code == 409
    monkeypatch.undo()
    d = soumettre(c, "pg_b2_b", BONNE, rid)
    assert d["verdict"] == "correct" and d["interaction_id"] is not None
    assert soumettre(c, "pg_b2_b", BONNE, rid)["interaction_id"] == d["interaction_id"]     # idempotence
    assert compter(base_neuve, "incident_correction") == 2
    assert compter(base_neuve, "interaction") == 1 and compter(base_neuve, "etat_maitrise") == 1
