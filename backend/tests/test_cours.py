"""Tests des mini-cours (COURS-1, 22/12/2026) : citations fidèles du tutoriel, couverture du noyau, route GET /cours.

Vérifie : chaque étape de cours/mini_cours.yaml se retrouve mot pour mot dans son passage du corpus ; une citation
altérée empêche le démarrage ; chaque compétence du noyau a un mini-cours, sauf C19 et C20 (absentes du tutoriel) ;
la route ne renvoie aucune ligne de solution ni de test, ne demande pas de session et ne change pas l'état BKT.
"""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from pfa08.chemins import RACINE_BACKEND
from pfa08.tuteur.banque import charger_banque_demonstrateur
from pfa08.tutoring.corpus import Corpus, Passage, charger_corpus
from pfa08.tutoring.cours import CoursNonConforme, _code_dans, charger_cours

pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from pfa08.api.app import creer_app, lire_configuration  # noqa: E402
from pfa08.api.stockage import StockageMemoire  # noqa: E402

FICHIER = RACINE_BACKEND / lire_configuration()["cours"]["fichier"]
SANS_SECTION = {"C19", "C20"}          # noyau, mais aucune section du tutoriel (en-tête de mini_cours.yaml)
TAILLE_MIN = 15                        # même règle que tests/test_liste_blanche.py et tests/test_aide.py


@pytest.fixture(scope="module")
def corpus() -> Corpus:
    return charger_corpus()


@pytest.fixture(scope="module")
def client():
    return TestClient(creer_app(StockageMemoire()))


def _ecrire(tmp_path: Path, competences: dict) -> Path:
    chemin = tmp_path / "cours.yaml"
    chemin.write_text(yaml.safe_dump({"version": 1, "competences": competences}, allow_unicode=True), encoding="utf-8")
    return chemin


def test_toutes_les_citations_sont_fideles(corpus):
    cours = charger_cours(corpus, FICHIER)              # lèverait CoursNonConforme
    assert sum(len(c.etapes) for c in cours.values()) >= 30


def test_noyau_couvert_sauf_competences_absentes_du_tutoriel(client, corpus):
    noyau = {c["id"] for c in client.get("/competences").json()["competences"] if c["noyau"]}
    cours = charger_cours(corpus, FICHIER)
    assert set(cours) == noyau - SANS_SECTION
    assert all(c.etapes for c in cours.values())


@pytest.mark.parametrize("modif", ["texte", "code", "passage"])
def test_citation_alteree_refusee(tmp_path, corpus, modif):
    etape = {"passage": "introduction#3.1.1", "texte": "Le signe égal (\"=\") est utilisé pour affecter une valeur",
             "code": ">>> width = 20\n>>> height = 5 * 9\n"}
    charger_cours(corpus, _ecrire(tmp_path, {"C01": [etape]}))          # version fidèle : acceptée
    alteree = dict(etape)
    alteree[modif] = {"texte": "Le signe égal sert à comparer", "code": ">>> width = 21\n",
                      "passage": "introduction#9.9"}[modif]
    with pytest.raises(CoursNonConforme):
        charger_cours(corpus, _ecrire(tmp_path, {"C01": [alteree]}))


def test_etape_vide_refusee(tmp_path, corpus):
    with pytest.raises(CoursNonConforme):
        charger_cours(corpus, _ecrire(tmp_path, {"C01": [{"passage": "introduction#3.1.1"}]}))


def test_code_compare_ligne_a_ligne_avec_indentation():
    passage = "Texte :\n\n   >>> for i in x:\n   ...     print(i)\n   0\n"
    assert _code_dans(">>> for i in x:\n...     print(i)\n", passage)
    assert not _code_dans(">>> for i in x:\n...  print(i)\n", passage)      # retrait modifié
    assert not _code_dans(">>> for i in x:\n0\n", passage)                  # lignes non consécutives


def test_route_renvoie_le_cours_et_sa_source(client):
    r = client.get("/cours/C01")
    assert r.status_code == 200
    corps = r.json()
    assert corps["competence_id"] == "C01" and corps["nom"] and corps["document"] == "tutoriel_python_fr"
    assert corps["etapes"][0]["passage_id"] == "introduction#3.1.1"
    assert corps["etapes"][0]["titre_section"] == "Les nombres"


def test_competence_sans_section_et_inconnue(client):
    assert client.get("/cours/C19").json()["etapes"] == []
    assert client.get("/cours/C99").status_code == 404


def test_aucune_solution_ni_test_dans_les_cours(client):
    secrets = set()
    for e in charger_banque_demonstrateur():
        for ligne in (e["tests"] + "\n" + e["solution"]).splitlines():
            if len(ligne.strip()) >= TAILLE_MIN and ligne.strip() not in e["enonce"]:
                secrets.add(ligne.strip())
    for c in client.get("/competences").json()["competences"]:
        texte = str(client.get(f"/cours/{c['id']}").json())
        assert not [s for s in secrets if s in texte], c["id"]


def test_sans_session_et_sans_effet_sur_l_etat(client):
    avant = client.get("/etat/eleve-cours").json()
    assert client.get("/cours/C05", headers={}).status_code == 200
    assert client.get("/etat/eleve-cours").json() == avant
