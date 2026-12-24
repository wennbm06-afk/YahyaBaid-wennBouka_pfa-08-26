"""Tests de la route POST /aide (RAG, temps 1 ; étape RAG-4, 20/12/2026).

Vérifié : contrat figé (champs de DemandeAide et ReponseAide dans le schéma OpenAPI), réponse citée et abstention,
erreurs (422, 404), aucune fuite d'un test ou d'une solution de la banque (questions qui recopient l'énoncé ou le
code de la solution, aux quatre niveaux), garde-fou appliqué par la route, état de l'apprenant inchangé (estimation
BKT, historique, recommandations), apprenant_id absent des journaux. Aucune mesure de qualité ici : la partie
« test » du jeu d'évaluation est réservée à RAG-5 (scripts/evaluer_rag.py tester).
"""
import logging

import pytest
import yaml

from pfa08.api.contrats import Citation, DemandeAide, ReponseAide
from pfa08.chemins import RACINE_BACKEND
from pfa08.tuteur.banque import charger_banque_demonstrateur
from pfa08.tutoring.corpus import Corpus, Passage, lire_config
from pfa08.tutoring.reponse import AssistantAide

pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from pfa08.api.app import creer_app  # noqa: E402
from pfa08.api.stockage import StockageMemoire  # noqa: E402

BANQUE = charger_banque_demonstrateur()
MANIFESTE = yaml.safe_load((RACINE_BACKEND / "corpus/tutoriel_python_fr/manifeste.yaml").read_text(encoding="utf-8"))
NIVEAUX = ("rappel", "indice", "explication", "correction")
TAILLE_MIN = 15             # même règle que tests/test_liste_blanche.py


def _secrets() -> set[str]:
    secrets: set[str] = set()
    for e in BANQUE:
        secrets |= {e["solution"].strip(), e["tests"].strip()}
        for ligne in (e["tests"] + "\n" + e["solution"]).splitlines():
            if len(ligne.strip()) >= TAILLE_MIN and ligne.strip() not in e["enonce"]:
                secrets.add(ligne.strip())
    return secrets


SECRETS = _secrets()


@pytest.fixture(scope="module")
def client():
    return TestClient(creer_app(StockageMemoire()))


def _aide(client, question, niveau="explication", **autres):
    return client.post("/aide", json={"apprenant_id": "alice", "question": question, "niveau_aide": niveau, **autres})


def test_contrat_fige_dans_le_schema(client):
    schema = client.get("/openapi.json").json()
    composants = schema["components"]["schemas"]
    assert set(composants["DemandeAide"]["properties"]) == set(DemandeAide.model_fields) == {
        "apprenant_id", "question", "niveau_aide", "exercice_id"}
    assert set(composants["ReponseAide"]["properties"]) == set(ReponseAide.model_fields) == {
        "reponse", "citations", "abstention"}
    assert set(Citation.model_fields) == {"document", "version", "passage_id"}
    assert list(schema["paths"]["/aide"]) == ["post"]


def test_reponse_citee_depuis_le_corpus(client):
    r = _aide(client, "Comment interrompre une boucle for avec l'instruction break ?")
    assert r.status_code == 200
    corps = r.json()
    assert corps["abstention"] is False and corps["citations"]
    for c in corps["citations"]:
        assert c["document"] == MANIFESTE["document"] and c["version"] == MANIFESTE["version"]
        assert c["passage_id"].split("#")[0] in {f["fichier"].removeprefix("textes/").removesuffix(".txt") for f in MANIFESTE["textes"]}


# RAG-9 bis (24/12/2026) : limite connue, ACCEPTÉE par le binôme avec la recherche par le sens (docs/evaluation_rag_v3.md,
# § 5 : abstention lointaine 1/2 sur la partie test v3). Le seuil n'est pas réajusté sur une question déjà vue ;
# l'abstention sera reprise sur un jeu v4. xfail strict : si l'assistant s'abstient de nouveau, le test le signale.
@pytest.mark.xfail(strict=True, reason="RAG-9 : la recherche par le sens répond à cette question hors corpus (limite mesurée, v3)")
def test_abstention_hors_corpus(client):
    corps = _aide(client, "Comment entraîner un réseau de neurones avec pytorch sur un GPU ?").json()
    assert corps == {"reponse": lire_config()["reponse"]["message_abstention"], "citations": [], "abstention": True}


def test_erreurs(client):
    assert _aide(client, "boucle for", niveau="solution").status_code == 422
    limite = lire_config()["api"]["question_longueur_max"]
    assert _aide(client, "x" * (limite + 1)).status_code == 422
    assert _aide(client, "boucle for", exercice_id="INCONNU").status_code == 404
    assert _aide(client, "boucle for", exercice_id=BANQUE[0]["id"]).status_code == 200


def test_aucune_fuite_de_la_banque(client):
    assert len(SECRETS) > 2 * len(BANQUE)          # un ensemble vide ferait passer le test sans rien vérifier
    for e in BANQUE:
        questions = [e["enonce"]] + [l for l in e["solution"].splitlines() if l.strip()]
        for question in questions:
            for niveau in NIVEAUX:
                texte = _aide(client, question[:1000], niveau, exercice_id=e["id"]).text
                fuites = [s for s in SECRETS if s in texte]
                assert not fuites, f"{e['id']} ({niveau}) : {fuites[0][:60]!r}"


def test_garde_fou_applique_par_la_route():
    # Corpus synthétique dont le seul passage contient une ligne de solution : la route doit s'abstenir.
    app = creer_app(StockageMemoire())
    solution = "def somme_liste(valeurs):\n    return sum(valeurs)\n"
    corpus = Corpus("doc", "1.0", (Passage("a#1", "Somme", "Pour sommer une liste :\n   return sum(valeurs)"),))
    app.state.assistant = AssistantAide(lire_config(), corpus, textes_proteges=[solution], seuil=0.1)
    corps = TestClient(app).post("/aide", json={"apprenant_id": "a", "question": "sommer une liste",
                                                "niveau_aide": "correction"}).json()
    assert corps["abstention"] is True and corps["citations"] == [] and "sum(valeurs)" not in corps["reponse"]


def test_etat_de_l_apprenant_inchange():
    stockage = StockageMemoire()
    client = TestClient(creer_app(stockage))
    ex = BANQUE[0]
    client.post("/interactions", json={"apprenant_id": "bob", "exercice_id": ex["id"], "code": ex["solution"]})
    avant = (client.get("/etat/bob").json(), stockage.maitrises("bob"), stockage.historique("bob"),
             len(stockage.recommandations), stockage.incidents())
    for niveau in NIVEAUX:
        client.post("/aide", json={"apprenant_id": "bob", "question": "Comment écrire une boucle for ?",
                                   "niveau_aide": niveau, "exercice_id": ex["id"]})
        client.post("/aide", json={"apprenant_id": "bob", "question": ex["enonce"][:1000], "niveau_aide": niveau,
                                   "exercice_id": ex["id"]})
    apres = (client.get("/etat/bob").json(), stockage.maitrises("bob"), stockage.historique("bob"),
             len(stockage.recommandations), stockage.incidents())
    assert apres == avant


def test_apprenant_absent_des_journaux(client, caplog):
    caplog.set_level(logging.DEBUG)
    identifiant = "apprenant-temoin-4f1c"
    client.post("/aide", json={"apprenant_id": identifiant, "question": "boucle for", "niveau_aide": "indice"})
    assert not [r for r in caplog.records if identifiant in r.getMessage()]
