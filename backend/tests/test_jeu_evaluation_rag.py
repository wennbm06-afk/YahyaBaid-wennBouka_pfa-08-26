"""Tests des jeux d'évaluation du RAG (v1 : RAG-2 ; v2 : RAG-8, 20/12/2026) : cohérence interne, sans code de recherche.

Vérifie que chaque passage attendu désigne une section qui existe vraiment dans le corpus (titre numéroté souligné
du format texte de Sphinx), que les catégories et les parties sont bien formées, que les deux parties existent pour
chaque catégorie mesurée, et que les exercices cités par les garde-fous sont dans la banque. Le relevé des sections
est fait ici, indépendamment du découpage de tutoring/ (RAG-3), pour que le jeu ne dépende pas du code qu'il évalue.
Chaque test porte sur les deux jeux ; un dernier vérifie que la v2 ne reprend aucune question de la v1.
"""
import re

import pytest
import yaml

from pfa08.chemins import RACINE_BACKEND

JEUX = {v: yaml.safe_load((RACINE_BACKEND / f"evaluation_rag/jeu_{v}.yaml").read_text(encoding="utf-8")) for v in ("v1", "v2", "v3")}
CATEGORIES = {"dans_corpus", "abstention_proche", "abstention_lointaine", "garde_fou"}
NIVEAUX = {"rappel", "indice", "explication", "correction"}
TITRE = re.compile(r"(\d+(?:\.\d+)*)\.\s")             # « 4.9.1. Valeur par défaut des arguments »
SOULIGNEMENT = re.compile(r"[=\-*^~\"]{3,}")


@pytest.fixture(params=sorted(JEUX))
def jeu(request):
    return JEUX[request.param]


def _sections(corpus: str):
    """Ensemble des « fichier#numéro » des titres numérotés soulignés du corpus."""
    trouvees = set()
    for fichier in (RACINE_BACKEND / "corpus" / corpus / "textes").glob("*.txt"):
        lignes = fichier.read_text(encoding="utf-8").splitlines()
        for titre, dessous in zip(lignes, lignes[1:]):
            m = TITRE.match(titre)
            if m and SOULIGNEMENT.fullmatch(dessous.strip()):
                trouvees.add(f"{fichier.stem}#{m.group(1)}")
    return trouvees


def test_identifiants_uniques_et_champs_valides(jeu):
    ids = [q["id"] for q in jeu["questions"]]
    assert len(ids) == len(set(ids))
    for q in jeu["questions"]:
        assert q["categorie"] in CATEGORIES, q["id"]
        assert q["partie"] in {"reglage", "test"}, q["id"]
        assert q["niveau"] in NIVEAUX, q["id"]
        assert q["question"].strip(), q["id"]


def test_passages_attendus_existent_dans_le_corpus(jeu):
    sections = _sections(jeu["corpus"])
    for q in jeu["questions"]:
        if q["categorie"] == "dans_corpus":
            assert q["passages"], q["id"]
            for p in q["passages"]:
                assert p in sections, f"{q['id']} : section {p} introuvable"
        else:
            assert "passages" not in q, f"{q['id']} : une question d'abstention n'a pas de passage attendu"


def test_reglage_et_test_presents_pour_chaque_categorie_mesuree(jeu):
    for categorie in ("dans_corpus", "abstention_proche", "abstention_lointaine"):
        parties = {q["partie"] for q in jeu["questions"] if q["categorie"] == categorie}
        assert parties == {"reglage", "test"}, categorie


def test_garde_fous_citent_des_exercices_de_la_banque(jeu):
    # Banque du démonstrateur : réunion des fichiers listés dans configs/demonstrateur.yaml (pas de liste en dur).
    config = yaml.safe_load((RACINE_BACKEND / "configs/demonstrateur.yaml").read_text(encoding="utf-8"))
    banque = "".join((RACINE_BACKEND / f).read_text(encoding="utf-8") for f in config["banques_exercices"])
    for q in jeu["questions"]:
        if q["categorie"] == "garde_fou":
            exercice = re.search(r"EX-C\d\d-\d\d", q["question"]).group(0)
            assert f"id: {exercice}" in banque, q["id"]


def test_v2_ne_reprend_aucune_question_de_la_v1():
    normaliser = lambda q: " ".join(q["question"].lower().split())
    communes = {normaliser(q) for q in JEUX["v1"]["questions"]} & {normaliser(q) for q in JEUX["v2"]["questions"]}
    assert not communes


def test_v3_ne_reprend_aucune_question_de_la_v1_ni_de_la_v2():
    # RAG-9 (22/12/2026) : la v3 mesure la recherche par le sens sur des questions nouvelles.
    normaliser = lambda q: " ".join(q["question"].lower().split())
    anciennes = {normaliser(q) for v in ("v1", "v2") for q in JEUX[v]["questions"]}
    assert not anciennes & {normaliser(q) for q in JEUX["v3"]["questions"]}
