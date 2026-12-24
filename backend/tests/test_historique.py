"""Tests de l'historique des réponses (HISTO-1, 23/12/2026) : GET /historique/{apprenant_id}.

Vérifie : la plus récente d'abord, avec le code envoyé, le verdict, la compétence et l'énoncé ; une variante garde
son exercice d'origine ; la correction vue est marquée ; la limite reponses_max est appliquée ; un apprenant inconnu
a une liste vide ; un compte n'est lisible qu'avec sa session (401/403) ; ni tests ni solution de référence dans la
réponse, même après une réponse fausse ; un incident figure, non compté, sans son détail (HISTO-2).
"""
from __future__ import annotations

import pytest

from pfa08.tuteur.banque import charger_banque_demonstrateur

pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from pfa08.api.app import creer_app  # noqa: E402
from pfa08.api.stockage import StockageMemoire  # noqa: E402

BANQUE = {e["id"]: e for e in charger_banque_demonstrateur()}
EX = BANQUE["EX-C01-01"]


@pytest.fixture()
def client():
    return TestClient(creer_app(StockageMemoire()))


def soumettre(client, apprenant, exercice_id, code, entete=None):
    r = client.post("/interactions", json={"apprenant_id": apprenant, "exercice_id": exercice_id, "code": code},
                    headers=entete or {})
    assert r.status_code == 200, r.text
    return r.json()


def test_reponses_detaillees_plus_recente_d_abord(client):
    soumettre(client, "h1", "EX-C01-01", "prenom = 'Bob'")                 # fausse
    soumettre(client, "h1", "EX-C01-01", EX["solution"])                   # juste
    corps = client.get("/historique/h1").json()
    assert corps["apprenant_id"] == "h1" and corps["reponses_max"] == 100
    derniere, premiere = corps["reponses"]
    assert derniere["correct"] is True and derniere["statut_execution"] == "ok" and derniere["code"] == EX["solution"]
    assert premiere["correct"] is False and premiere["statut_execution"] == "echec_test"
    assert premiere["code"] == "prenom = 'Bob'"
    assert premiere["competence"] == "C01" and premiere["enonce"] == EX["enonce"] and premiere["origine"] == "EX-C01-01"
    assert premiere["horodatage"] <= derniere["horodatage"]
    assert premiere["correction_vue"] is False


def test_ni_tests_ni_solution_apres_une_reponse_fausse(client):
    soumettre(client, "h2", "EX-C01-01", "age = 1")
    texte = client.get("/historique/h2").text
    assert EX["tests"].strip() not in texte and EX["solution"].strip() not in texte
    for ligne in EX["tests"].splitlines():
        if ligne.strip():
            assert ligne.strip() not in texte


def test_variante_et_correction_vue(client):
    assert client.post("/corrections", json={"apprenant_id": "h3", "exercice_id": "EX-C01-01"}).status_code == 200
    soumettre(client, "h3", "EX-C01-01-V1", "x = 1")
    (ligne,) = client.get("/historique/h3").json()["reponses"]
    assert ligne["exercice_id"] == "EX-C01-01-V1" and ligne["origine"] == "EX-C01-01" and ligne["competence"] == "C01"
    assert ligne["correction_vue"] is False                                 # vue sur l'exercice, pas sur la variante


def test_limite_et_apprenant_inconnu(client):
    client.app.state.tuteur.reponses_max = 2
    for i in range(3):
        soumettre(client, "h4", "EX-C01-01", f"prenom = {i}")
    codes = [r["code"] for r in client.get("/historique/h4").json()["reponses"]]
    assert codes == ["prenom = 2", "prenom = 1"]
    assert client.get("/historique/personne").json()["reponses"] == []


def test_compte_lisible_seulement_avec_sa_session(client):
    session = client.post("/comptes", json={"pseudonyme": "histo", "mot_de_passe": "Essai-2026-xyz"}).json()
    entete = {"Authorization": f"Bearer {session['jeton']}"}
    soumettre(client, "histo", "EX-C01-01", "prenom = 'Ada'", entete)
    assert client.get("/historique/histo").status_code == 401
    autre = client.post("/comptes", json={"pseudonyme": "autre", "mot_de_passe": "Essai-2026-xyz"}).json()
    assert client.get("/historique/histo", headers={"Authorization": f"Bearer {autre['jeton']}"}).status_code == 403
    r = client.get("/historique/histo", headers=entete)
    assert r.status_code == 200 and r.json()["reponses"][0]["code"] == "prenom = 'Ada'"


def test_incident_montre_non_compte_sans_son_detail(client, monkeypatch):
    # HISTO-2 : une réponse arrêtée par un incident figure dans l'historique, marquée non comptée ; le détail de
    # l'incident (ici volontairement les tests de l'exercice) ne sort pas.
    from pfa08.domain_model.sandbox import ResultatExecution
    soumettre(client, "h5", "EX-C01-01", "prenom = 'Bob'")
    with monkeypatch.context() as m:
        m.setattr("pfa08.tuteur.service.executer",
                  lambda *a, **k: ResultatExecution(False, "erreur_correcteur", EX["tests"], EX["tests"]))
        client.post("/interactions", json={"apprenant_id": "h5", "exercice_id": "EX-C01-01", "code": "prenom = 'Ada'"})
    r = client.get("/historique/h5")
    incident, comptee = r.json()["reponses"]
    assert incident["comptee"] is False and incident["statut_execution"] == "erreur_correcteur"
    assert incident["code"] == "prenom = 'Ada'" and incident["correct"] is False
    assert comptee["comptee"] is True and comptee["statut_execution"] == "echec_test"
    for ligne in EX["tests"].splitlines():
        if ligne.strip():
            assert ligne.strip() not in r.text
