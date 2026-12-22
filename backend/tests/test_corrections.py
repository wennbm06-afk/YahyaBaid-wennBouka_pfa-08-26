"""Tests des corrections (CORR-1, 22/12/2026) : la correction est proposée, mais l'exercice n'est pas compté.

Vérifie : POST /corrections renvoie la solution (jamais les tests) et un exercice similaire de la même compétence ;
ensuite POST /interactions sur cet exercice répond 409 et l'estimation BKT ne bouge pas ; POST /essais corrige
sans rien enregistrer ; l'exercice similaire, lui, est compté normalement ; le contrôle d'accès des comptes
s'applique ; un autre apprenant n'est pas concerné.
"""
from __future__ import annotations

import pytest

from pfa08.corrections.depot import DepotCorrectionsMemoire
from pfa08.corrections.service import ServiceCorrections
from pfa08.tuteur.banque import charger_banque_demonstrateur
from pfa08.tuteur.variantes import charger_variantes_demonstrateur

pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from pfa08.api.app import creer_app  # noqa: E402
from pfa08.api.stockage import StockageMemoire  # noqa: E402

BANQUE = {e["id"]: e for e in charger_banque_demonstrateur()}
VARIANTES = charger_variantes_demonstrateur(BANQUE)
TOUS = {**BANQUE, **VARIANTES}
EX = BANQUE["EX-C01-01"]


@pytest.fixture()
def client():
    return TestClient(creer_app(StockageMemoire()))


def test_correction_proposee_sans_les_tests(client):
    r = client.post("/corrections", json={"apprenant_id": "corr-a", "exercice_id": EX["id"]})
    assert r.status_code == 200
    corps = r.json()
    assert corps["solution"] == EX["solution"] and EX["tests"].strip() not in r.text
    assert corps["exercice_similaire"] == "EX-C01-01-V1"          # VAR-1 : la première variante d'abord
    similaire = TOUS[corps["exercice_similaire"]]
    assert similaire["competence"] == EX["competence"] and similaire["origine"] == EX["id"]


def test_exercice_corrige_plus_compte_et_estimation_inchangee(client):
    client.post("/corrections", json={"apprenant_id": "corr-b", "exercice_id": EX["id"]})
    avant = client.get("/etat/corr-b").json()
    r = client.post("/interactions", json={"apprenant_id": "corr-b", "exercice_id": EX["id"], "code": EX["solution"]})
    assert r.status_code == 409
    assert client.get("/etat/corr-b").json() == avant


def test_essai_corrige_sans_rien_enregistrer(client):
    avant = client.get("/etat/corr-c").json()
    juste = client.post("/essais", json={"apprenant_id": "corr-c", "exercice_id": EX["id"], "code": EX["solution"]}).json()
    faux = client.post("/essais", json={"apprenant_id": "corr-c", "exercice_id": EX["id"], "code": "x = None"}).json()
    assert juste["correct"] is True and juste["compte"] is False and faux["correct"] is False
    assert client.get("/etat/corr-c").json() == avant


def test_exercice_similaire_compte_normalement(client):
    similaire = client.post("/corrections", json={"apprenant_id": "corr-d", "exercice_id": EX["id"]}).json()["exercice_similaire"]
    r = client.post("/interactions", json={"apprenant_id": "corr-d", "exercice_id": similaire, "code": TOUS[similaire]["solution"]})
    assert r.status_code == 200 and r.json()["correct"] is True and r.json()["maitrise"] is not None


def test_autre_apprenant_non_concerne(client):
    client.post("/corrections", json={"apprenant_id": "corr-e", "exercice_id": EX["id"]})
    r = client.post("/interactions", json={"apprenant_id": "corr-f", "exercice_id": EX["id"], "code": EX["solution"]})
    assert r.status_code == 200


def test_liste_des_corrections_vues(client):
    assert client.get("/corrections/corr-h").json() == []
    client.post("/corrections", json={"apprenant_id": "corr-h", "exercice_id": EX["id"]})
    assert client.get("/corrections/corr-h").json() == [EX["id"]]


def test_exercice_inconnu(client):
    assert client.post("/corrections", json={"apprenant_id": "corr-g", "exercice_id": "EX-X"}).status_code == 404
    assert client.post("/essais", json={"apprenant_id": "corr-g", "exercice_id": "EX-X", "code": "x"}).status_code == 404


def test_acces_reserve_au_compte(client):
    jeton = client.post("/comptes", json={"pseudonyme": "corr_alice", "mot_de_passe": "mot-de-passe-1"}).json()["jeton"]
    demande = {"apprenant_id": "corr_alice", "exercice_id": EX["id"]}
    assert client.post("/corrections", json=demande).status_code == 401
    assert client.post("/corrections", json=demande, headers={"Authorization": f"Bearer {jeton}"}).status_code == 200


def test_similaire_le_plus_proche_puis_aucun():
    exercices = {i: {"id": i, "competence": "C01", "difficulte": d, "solution": ""} for i, d in (("A", 1), ("B", 3), ("C", 2))}
    service = ServiceCorrections(DepotCorrectionsMemoire(), exercices)
    assert service.montrer("x", "A")[1] == "C"                # difficulté 2, plus proche de 1 que 3
    assert service.montrer("x", "C")[1] == "B"                # A et C déjà corrigés
    assert service.montrer("x", "B")[1] is None               # plus aucun exercice non corrigé
