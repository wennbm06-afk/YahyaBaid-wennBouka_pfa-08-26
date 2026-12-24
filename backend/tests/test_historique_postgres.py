"""Historique des réponses dans PostgreSQL (HISTO-1, 23/12/2026) : mêmes réponses qu'en mémoire.

Vérifié : après un redémarrage de l'API (seconde application sur la même base), GET /historique relit la table
interaction, la plus récente d'abord, avec le code envoyé, le verdict, la date fixée par la base et la limite.
Nécessite PFA08_TEST_DSN (voir outils_postgres.py).
"""
import uuid

from outils_postgres import client, dsn, pytestmark  # noqa: F401  (fixtures importées pour pytest)


def test_historique_relu_apres_redemarrage(dsn):
    apprenant = f"pg-histo-{uuid.uuid4().hex[:8]}"            # unique : la base de test peut garder d'autres données
    c = client(dsn)
    for code in ("prenom = 1", "prenom = 'Ada'\nage = 36"):
        assert c.post("/interactions", json={"apprenant_id": apprenant, "exercice_id": "EX-C01-01", "code": code}).status_code == 200
    redemarre = client(dsn)
    reponses = redemarre.get(f"/historique/{apprenant}").json()["reponses"]
    assert [r["code"] for r in reponses] == ["prenom = 'Ada'\nage = 36", "prenom = 1"]
    assert [r["correct"] for r in reponses] == [True, False]
    assert reponses[1]["statut_execution"] == "echec_test" and reponses[0]["competence"] == "C01"
    assert reponses[1]["horodatage"] <= reponses[0]["horodatage"]
    redemarre.app.state.tuteur.reponses_max = 1
    assert len(redemarre.get(f"/historique/{apprenant}").json()["reponses"]) == 1


def test_incident_relu_non_compte(dsn, monkeypatch):
    # HISTO-2 : l'incident est relu de incident_correction, marqué non compté, le plus récent d'abord.
    from pfa08.domain_model.sandbox import ResultatExecution
    apprenant = f"pg-histo-{uuid.uuid4().hex[:8]}"
    c = client(dsn)
    assert c.post("/interactions", json={"apprenant_id": apprenant, "exercice_id": "EX-C01-01", "code": "prenom = 1"}).status_code == 200
    monkeypatch.setattr("pfa08.tuteur.service.executer",
                        lambda *a, **k: ResultatExecution(False, "incident_technique", "trace", "trace"))
    c.post("/interactions", json={"apprenant_id": apprenant, "exercice_id": "EX-C01-01", "code": "prenom = 2"})
    reponses = client(dsn).get(f"/historique/{apprenant}").json()["reponses"]
    assert [(r["code"], r["comptee"], r["statut_execution"]) for r in reponses] == [
        ("prenom = 2", False, "incident_technique"), ("prenom = 1", True, "echec_test")]
