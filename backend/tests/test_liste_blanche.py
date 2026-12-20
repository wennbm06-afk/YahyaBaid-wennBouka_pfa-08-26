"""Liste blanche : aucun test ni aucune solution d'exercice ne sort du serveur (S8, étape B3, 17/12/2026).

Contrôlé partout où l'on peut les trouver :
  * réponses : les 46 appels de l'instantané (configs/instantane_api.yaml, toutes les routes), plus des
    soumissions fausses, un incident et l'émission de recommandations ;
  * erreurs : 404, 409, 422, et une erreur interne (500) provoquée avec un message qui contient des tests ;
  * traces : tous les journaux (logging) émis pendant ces appels, niveau DEBUG compris ;
  * ressources statiques : l'API n'en sert aucune ; documentation (/docs, /redoc) et schéma OpenAPI vérifiés ;
  * paquet frontend : sources (frontend/src, public, index.html) et, s'il a été construit, frontend/dist.
« Secret » = solution complète, tests complets, et chaque ligne de test ou de solution assez longue pour être
distinctive (TAILLE_MIN caractères), sauf si elle figure dans l'énoncé public de son exercice (aucune au 17/12).
"""
import logging
import uuid

import pytest
import yaml

from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET
from pfa08.tuteur.banque import charger_banque_demonstrateur

pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402
from starlette.routing import Mount  # noqa: E402

from pfa08.api.app import creer_app  # noqa: E402
from pfa08.api.stockage import StockageMemoire  # noqa: E402
from pfa08.domain_model.sandbox import ResultatExecution  # noqa: E402
from pfa08.rejeu.instantane import prendre_instantane  # noqa: E402

BANQUE = charger_banque_demonstrateur()
TAILLE_MIN = 15
FRONTEND = RACINE_PROJET / "frontend"
EXTENSIONS_FRONTEND = {".ts", ".tsx", ".js", ".mjs", ".css", ".html", ".json", ".map", ".txt", ".svg"}


def _secrets() -> set[str]:
    secrets: set[str] = set()
    for e in BANQUE:
        secrets |= {e["solution"].strip(), e["tests"].strip()}
        for ligne in (e["tests"] + "\n" + e["solution"]).splitlines():
            ligne = ligne.strip()
            if len(ligne) >= TAILLE_MIN and ligne not in e["enonce"]:
                secrets.add(ligne)
    return secrets


SECRETS = _secrets()


def _verifier(texte: str, ou: str) -> None:
    fuites = [s for s in SECRETS if s in texte]
    assert not fuites, f"{ou} : {len(fuites)} fragment(s) de test ou de solution, dont {fuites[0][:60]!r}"


def test_secrets_non_vides():
    # Garde-fou : un ensemble vide ferait passer tous les tests ci-dessous sans rien vérifier.
    assert len(SECRETS) > 2 * len(BANQUE)


def test_reponses_erreurs_et_traces(caplog, monkeypatch):
    caplog.set_level(logging.DEBUG)
    appels = yaml.safe_load((RACINE_BACKEND / "configs/instantane_api.yaml").read_text(encoding="utf-8"))["appels"]
    reponses, openapi = prendre_instantane(appels)
    # Seules les réponses comptent : les requêtes enregistrées contiennent le code soumis (parfois une solution).
    textes = [str(r["reponse"]) for r in reponses] + [str(openapi)]
    client = TestClient(creer_app(StockageMemoire()), raise_server_exceptions=False)
    ex = BANQUE[0]
    # Réponses fausses (les tests échouent : leur trace ne doit pas remonter), incident, émission.
    for code in ("def x(): pass", "raise ValueError('x')", "assert False", ex["solution"].replace("return", "pass #")):
        textes.append(client.post("/interactions", json={"apprenant_id": "lb", "exercice_id": ex["id"], "code": code}).text)
    textes.append(client.post("/recommandations", json={"apprenant_id": "lb", "emission_id": str(uuid.uuid4())}).text)
    rid = str(uuid.uuid4())
    with monkeypatch.context() as m:
        m.setattr("pfa08.tuteur.service.executer",
                  lambda *a, **k: ResultatExecution(False, "erreur_correcteur", ex["tests"], ex["tests"]))
        textes.append(client.post("/interactions", json={"apprenant_id": "lb", "exercice_id": ex["id"], "code": "x",
                                                         "requete_id": rid}).text)
        textes.append(client.post("/interactions", json={"apprenant_id": "lb", "exercice_id": ex["id"], "code": "y",
                                                         "requete_id": rid}).text)                     # 409
    # Erreur interne dont le message contient des tests : le corps 500 ne doit pas le recopier.
    with monkeypatch.context() as m:
        def panne(*a, **k):
            raise RuntimeError(ex["tests"])
        m.setattr("pfa08.tuteur.service.Tuteur.soumettre", panne)
        r = client.post("/interactions", json={"apprenant_id": "lb", "exercice_id": ex["id"], "code": "x"})
        assert r.status_code == 500
        textes.append(r.text)
    for i, t in enumerate(textes):
        _verifier(t, f"réponse {i}")
    # Traces : la 500 provoquée ci-dessus porte volontairement un secret dans son exception ; on contrôle les
    # messages des journaux et les traces de tous les autres enregistrements.
    for rec in caplog.records:
        _verifier(rec.getMessage(), f"journal {rec.name}")
        if rec.exc_text and "RuntimeError" not in rec.exc_text:
            _verifier(rec.exc_text, f"trace {rec.name}")


def test_aucune_ressource_statique_et_documentation_sans_secret():
    app = creer_app(StockageMemoire())
    assert not [r for r in app.routes if isinstance(r, Mount)]       # aucun répertoire servi
    client = TestClient(app)
    for chemin in ("/docs", "/redoc", "/openapi.json"):
        r = client.get(chemin)
        assert r.status_code == 200
        _verifier(r.text, chemin)


def _fichiers_frontend():
    yield FRONTEND / "index.html"
    for dossier in ("src", "public", "dist"):
        racine = FRONTEND / dossier
        if racine.is_dir():
            yield from (f for f in racine.rglob("*") if f.is_file() and f.suffix in EXTENSIONS_FRONTEND)


def test_paquet_frontend_sans_secret():
    fichiers = list(_fichiers_frontend())
    assert len(fichiers) > 10
    for f in fichiers:
        _verifier(f.read_text(encoding="utf-8", errors="replace"), str(f.relative_to(RACINE_PROJET)))


def test_le_detecteur_signale_une_fuite():
    # Garde-fou : une seule ligne de test glissée dans un texte doit être signalée.
    ligne = max(BANQUE[0]["tests"].splitlines(), key=len).strip()
    with pytest.raises(AssertionError):
        _verifier(f'{{"enonce": "... {ligne} ..."}}', "texte piégé")
