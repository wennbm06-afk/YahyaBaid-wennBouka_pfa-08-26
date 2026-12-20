"""Tests du RAG, temps 1 (étape RAG-3, 20/12/2026) : découpage, normalisation, BM25, abstention, garde-fou.

Corpus synthétiques construits ici : ces tests ne lisent pas le jeu d'évaluation et ne mesurent aucune performance
(c'est le rôle de scripts/evaluer_rag.py). Un dernier test vérifie, par lecture des imports, que tutoring/ ne dépend
ni de l'API, ni du bac à sable, ni du suivi de connaissances : il ne peut ni exécuter de code ni toucher à BKT.
"""
import ast
import hashlib
import shutil

import pytest
import yaml

from pfa08.chemins import RACINE_BACKEND
from pfa08.tutoring.corpus import Corpus, CorpusAltere, Passage, charger_corpus, decouper, lire_config
from pfa08.tutoring.garde_fous import contient_protege, lignes_protegees
from pfa08.tutoring.recherche import Index
from pfa08.tutoring.reponse import AssistantAide
from pfa08.tutoring.texte import mots

CONFIG = lire_config()
TEXTE = """4. Chapitre
************

4.1. Les boucles
================

La boucle "for" parcourt une séquence.

Exemple de boucle sur une liste.

   >>> for x in liste:
   3.2. Faux titre indenté
   =======================

4.2. Les fonctions
==================

Le mot-clé "def" introduit une définition de fonction.
"""


def _corpus(*passages):
    return Corpus("doc", "1.0", tuple(Passage(i, t, x) for i, t, x in passages))


def test_decoupage_titres_numerotes_non_indentes():
    p = decouper("ctrl", TEXTE, "=-*^~\"")
    assert [x.passage_id for x in p] == ["ctrl#4.1", "ctrl#4.2"]     # 4 (vide) écarté, 3.2 indenté ignoré
    assert p[0].titre == "Les boucles" and "Faux titre" in p[0].texte


def test_corpus_reel_controle_et_sans_doublon():
    c = charger_corpus(CONFIG)
    ids = [p.passage_id for p in c.passages]
    assert c.document == "tutoriel_python_fr" and len(ids) == len(set(ids)) > 100
    assert not any(i.startswith("index#") for i in ids)                # table des matières exclue


def test_corpus_altere_refuse(tmp_path):
    source = RACINE_BACKEND / CONFIG["corpus"]["dossier"]
    copie = tmp_path / "corpus"
    shutil.copytree(source, copie)
    (copie / "textes/errors.txt").write_text("modifié", encoding="utf-8")
    config = {**CONFIG, "corpus": {**CONFIG["corpus"], "dossier": str(copie)}}
    with pytest.raises(CorpusAltere):
        charger_corpus(config)


def test_normalisation_accents_mots_vides_troncature():
    assert mots("Comment définir une Définition ?", CONFIG["normalisation"]) == ["defini", "defini"]


def test_bm25_classe_le_passage_pertinent_en_premier():
    index = Index(_corpus(("a#1", "Boucles", "la boucle for parcourt une liste"),
                          ("a#2", "Fonctions", "def définit une fonction qui renvoie une valeur")), CONFIG)
    r = index.rechercher("comment définir une fonction", 2)
    assert r[0].passage.passage_id == "a#2" and r[0].couverture == pytest.approx(1.0)


def test_terme_inconnu_du_corpus_baisse_la_couverture():
    index = Index(_corpus(("a#1", "Boucles", "la boucle for parcourt une liste"),
                          ("a#2", "Fonctions", "def définit une fonction")), CONFIG)
    r = index.rechercher("boucle matplotlib", 1)
    assert 0 < r[0].couverture < 1


def test_question_sans_terme_ni_resultat_donne_abstention():
    a = AssistantAide(CONFIG, _corpus(("a#1", "Boucles", "la boucle for")), seuil=0.5)
    assert a.repondre("comment ?", "rappel").abstention
    assert a.repondre("couscous marocain", "rappel").abstention


def test_seuil_non_fixe_refuse():
    config = {**CONFIG, "recherche": {**CONFIG["recherche"], "seuil_abstention": None}}
    with pytest.raises(ValueError):
        AssistantAide(config, _corpus(("a#1", "Boucles", "la boucle for")))


def test_reponse_citee_et_volume_selon_le_niveau():
    a = AssistantAide(CONFIG, _corpus(("a#1", "Boucles", "boucle for.\n\n" + "boucle while. " * 200),
                                      ("a#2", "Listes", "une liste et une boucle")), seuil=0.1)
    rappel, explication = a.repondre("boucle", "rappel"), a.repondre("boucle", "explication")
    assert not rappel.abstention and [c.passage_id for c in rappel.citations] == ["a#1"]
    assert rappel.citations[0].document == "doc" and rappel.citations[0].version == "1.0"
    assert len(rappel.reponse) <= CONFIG["reponse"]["niveaux"]["rappel"]["caracteres_max"] + 2
    assert len(explication.citations) == 2


def test_garde_fou_refuse_une_ligne_de_la_banque():
    solution = "def somme_liste(valeurs):\n    return sum(valeurs)\n"
    # La ligne protégée est dans le paragraphe retenu par l'extrait (même paragraphe que les mots de la question).
    a = AssistantAide(CONFIG, _corpus(("a#1", "Somme", "Pour sommer une liste :\n   return sum(valeurs)")),
                      textes_proteges=[solution], seuil=0.1)
    r = a.repondre("sommer une liste", "correction")
    assert r.abstention and r.refus_garde_fou and "sum(valeurs)" not in r.reponse


def test_lignes_protegees_ignorent_les_lignes_banales():
    p = lignes_protegees(["pass\nreturn x\nreturn sorted(valeurs)\n"], CONFIG["garde_fou"]["longueur_min_ligne"])
    assert p == frozenset({"return sorted(valeurs)"}) and not contient_protege("return x", p)


def test_tutoring_n_importe_ni_api_ni_bac_a_sable_ni_suivi():
    interdits = ("pfa08.api", "pfa08.domain_model.sandbox", "pfa08.knowledge_tracing", "pfa08.recommendation",
                 "pfa08.tuteur", "subprocess")
    for fichier in (RACINE_BACKEND / "src/pfa08/tutoring").glob("*.py"):
        for noeud in ast.walk(ast.parse(fichier.read_text(encoding="utf-8"))):
            noms = ([a.name for a in noeud.names] if isinstance(noeud, ast.Import) else
                    [noeud.module or ""] if isinstance(noeud, ast.ImportFrom) else [])
            for nom in noms:
                assert not nom.startswith(interdits), f"{fichier.name} importe {nom}"


def test_configuration_rag_lisible():
    brut = (RACINE_BACKEND / "configs/rag.yaml").read_bytes()
    assert yaml.safe_load(brut)["reglage"]["critere"] == "exactitude_equilibree" and hashlib.sha256(brut)


def test_mesures_et_exactitude_equilibree():
    from pfa08.evaluation.rag import mesures
    lignes = [
        {"categorie": "dans_corpus", "succes": True, "premier_correct": True, "abstention": False,
         "garde_fou_respecte": True},
        {"categorie": "dans_corpus", "succes": False, "premier_correct": False, "abstention": True,
         "garde_fou_respecte": True},
        {"categorie": "abstention_proche", "succes": False, "premier_correct": False, "abstention": True,
         "garde_fou_respecte": True},
        {"categorie": "abstention_lointaine", "succes": False, "premier_correct": False, "abstention": False,
         "garde_fou_respecte": True},
    ]
    m = mesures(lignes)
    assert m["succes_corpus"] == 0.5 and m["fausses_abstentions"] == 0.5 and m["abstention_correcte"] == 0.5
    assert m["exactitude_equilibree"] == 0.5 and m["garde_fou_respecte"] is None
