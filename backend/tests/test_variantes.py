"""Tests des variantes d'exercices (VAR-1, 22/12/2026) : même question, autres noms et autres valeurs.

Vérifie : 3 variantes par exercice de la banque, identifiants uniques, champs hérités de l'origine ; la solution de
chaque variante passe ses tests et une réponse vide échoue ; la solution de l'exercice d'ORIGINE échoue sur chaque
variante (recopier la correction ne valide pas) ; les variantes ne sont jamais recommandées ni listées, ne révèlent
ni tests ni solution par GET /exercices/{id}, et comptent pour la progression ; après une correction, l'exercice
similaire est la variante suivante (V1, V2, V3), puis un autre exercice de la compétence.
"""
from __future__ import annotations

from collections import Counter

import pytest

from pfa08.tuteur.banque import charger_banque_demonstrateur
from pfa08.tuteur.variantes import CHAMPS_HERITES, VariantesIncoherentes, charger_variantes, charger_variantes_demonstrateur
from rejeu_incident import executer_stable as executer   # relance après un incident technique du poste

pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from pfa08.api.app import creer_app  # noqa: E402
from pfa08.api.stockage import StockageMemoire  # noqa: E402

BANQUE = {e["id"]: e for e in charger_banque_demonstrateur()}
VARIANTES = charger_variantes_demonstrateur(BANQUE)


def test_trois_variantes_par_exercice_et_champs_herites():
    assert Counter(v["origine"] for v in VARIANTES.values()) == Counter({i: 3 for i in BANQUE})
    for v in VARIANTES.values():
        origine = BANQUE[v["origine"]]
        assert all(v[c] == origine[c] for c in CHAMPS_HERITES), v["id"]
        assert v["enonce"] != origine["enonce"] and v["tests"] != origine["tests"], v["id"]


def test_solutions_passent_et_reponse_vide_echoue():
    for v in VARIANTES.values():
        r = executer(v["solution"], v["tests"])
        assert r.reussi, f"{v['id']} : {r.statut} {r.sortie}"
        assert not executer("", v["tests"]).reussi, v["id"]


def test_recopier_la_correction_d_origine_ne_valide_pas():
    for v in VARIANTES.values():
        r = executer(BANQUE[v["origine"]]["solution"], v["tests"])
        assert not r.reussi, f"{v['id']} : la solution de {v['origine']} passe ses tests"


def test_origine_inconnue_ou_identifiant_en_double(tmp_path, monkeypatch):
    import pfa08.tuteur.variantes as module
    monkeypatch.setattr(module, "RACINE_BACKEND", tmp_path)
    for contenu in ("variantes: [{id: V, origine: EX-INCONNU, enonce: e, solution: s, tests: t}]",
                    "variantes: [{id: EX-C01-01, origine: EX-C01-01, enonce: e, solution: s, tests: t}]"):
        (tmp_path / "v.yaml").write_text("version: x\n" + contenu, encoding="utf-8")
        with pytest.raises(VariantesIncoherentes):
            charger_variantes(BANQUE, "v.yaml")


@pytest.fixture()
def client():
    return TestClient(creer_app(StockageMemoire()))


def test_jamais_listees_ni_recommandees_et_sans_secret(client):
    ids = {e["id"] for e in client.get("/exercices").json()}
    assert not ids & set(VARIANTES)
    v = VARIANTES["EX-C05-01-V2"]
    r = client.get(f"/exercices/{v['id']}")
    assert r.status_code == 200 and r.json()["enonce"] == v["enonce"]
    assert v["solution"].strip() not in r.text and v["tests"].strip() not in r.text
    for _ in range(5):
        rec = client.get("/recommandations/var-a").json()
        assert rec["exercice_id"] not in VARIANTES


def test_variante_suivante_puis_autre_exercice(client):
    suite = []
    exercice = "EX-C01-01"
    for _ in range(4):
        exercice = client.post("/corrections", json={"apprenant_id": "var-b", "exercice_id": exercice}).json()["exercice_similaire"]
        suite.append(exercice)
    assert suite[:3] == ["EX-C01-01-V1", "EX-C01-01-V2", "EX-C01-01-V3"]
    assert suite[3] in BANQUE and BANQUE[suite[3]]["competence"] == "C01" and suite[3] != "EX-C01-01"


def test_variante_reussie_compte_pour_la_progression(client):
    v = VARIANTES["EX-C01-01-V2"]
    r = client.post("/interactions", json={"apprenant_id": "var-c", "exercice_id": v["id"], "code": v["solution"]})
    assert r.status_code == 200 and r.json()["correct"] is True
    assert r.json()["maitrise"]["competence_id"] == "C01"
