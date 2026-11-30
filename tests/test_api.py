"""R11 : une réponse d'exercice traverse correction isolée -> BKT -> contrat de sortie sans ambiguïté."""
import pytest

pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from pfa08.api.app import app  # noqa: E402

client = TestClient(app)
BONNE = 'def signe(n):\n    if n > 0:\n        return "positif"\n    elif n < 0:\n        return "negatif"\n    return "nul"'


def test_sante():
    assert client.get("/sante").json()["statut"] == "ok"


def test_boucle_complete_et_monotonie():
    r1 = client.post("/interactions", json={"apprenant_id": "a1", "exercice_id": "EX-C05-01", "code": BONNE}).json()
    assert r1["correct"] and r1["statut_execution"] == "ok"
    m = r1["maitrise"]
    assert m["l_posterior"] > 0.2                       # une réussite augmente la maîtrise (L0 = 0.2)
    assert m["l_prior_suivant"] >= m["l_posterior"]     # la transition sans oubli ne fait pas baisser
    r2 = client.post("/interactions", json={"apprenant_id": "a1", "exercice_id": "EX-C05-01", "code": "def signe(n): return 1"}).json()
    assert not r2["correct"] and r2["statut_execution"] == "echec_test"
    # le prior de la 2e réponse est le prior_suivant de la 1re (pas de fuite, pas de perte d'état)
    assert r2["maitrise"]["p_predite"] == pytest.approx(m["l_prior_suivant"] * 0.9 + (1 - m["l_prior_suivant"]) * 0.15)


def test_exercice_inconnu():
    assert client.post("/interactions", json={"apprenant_id": "a", "exercice_id": "X", "code": ""}).status_code == 404
