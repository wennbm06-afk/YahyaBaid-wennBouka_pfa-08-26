"""Tests des options de recherche de RAG-8 (20/12/2026) : poids des titres et synonymes.

Corpus synthétiques construits ici, sans le jeu d'évaluation. Vérifié : valeurs neutres = comportement de RAG-3 ;
un synonyme relie une question française à un passage anglais (score et couverture) ; le poids des titres fait passer
devant le passage dont le TITRE porte la notion ; les groupes sont normalisés comme le texte.
"""
import copy

from pfa08.evaluation.rag import configuration_essayee
from pfa08.tutoring.corpus import Corpus, Passage, lire_config
from pfa08.tutoring.recherche import Index

CONFIG = lire_config()


def _corpus(*passages):
    return Corpus("doc", "1.0", tuple(Passage(i, t, x) for i, t, x in passages))


def _config(poids=1, synonymes=False, groupes=None):
    config = configuration_essayee(CONFIG, poids, synonymes)
    if groupes is not None:
        config["recherche"]["synonymes"]["groupes"] = groupes
    return config


def test_valeurs_neutres_identiques_au_comportement_initial():
    corpus = _corpus(("a#1", "Les fichiers", "Ouvrir un fichier avec open."), ("b#2", "Les listes", "Une liste de fichiers."))
    neutre = Index(corpus, _config())
    sans_options = copy.deepcopy(CONFIG)
    del sans_options["recherche"]["poids_titre"], sans_options["recherche"]["synonymes"]
    ancien = Index(corpus, sans_options)
    assert neutre.rechercher("ouvrir un fichier", 2) == ancien.rechercher("ouvrir un fichier", 2)


def test_synonyme_relie_le_francais_a_une_section_anglaise():
    corpus = _corpus(("io#7", "Reading files", "Use open() and read() on the file object."),
                     ("fr#1", "Boucles", "Une boucle parcourt une séquence."))
    question = "comment lire un fichier"
    sans = Index(corpus, _config(synonymes=False)).rechercher(question, 2)
    avec = Index(corpus, _config(synonymes=True, groupes=[["lire", "read"], ["fichier", "file", "files"]])).rechercher(question, 2)
    assert not sans                                     # aucun mot commun : rien n'est trouvé
    assert avec and avec[0].passage.passage_id == "io#7" and avec[0].couverture == 1.0


def test_poids_du_titre_fait_passer_la_section_qui_porte_la_notion():
    corpus = _corpus(("c#9", "Classes", "Une fonction définie dans une classe est une méthode. " * 3),
                     ("f#4", "Définir des fonctions", "Le mot-clé def introduit la définition."))
    question = "définir une fonction"
    assert Index(corpus, _config(poids=1)).rechercher(question, 1)[0].passage.passage_id == "c#9"
    assert Index(corpus, _config(poids=3)).rechercher(question, 1)[0].passage.passage_id == "f#4"


def test_groupes_normalises_comme_le_texte():
    index = Index(_corpus(("a#1", "T", "x")), _config(synonymes=True, groupes=[["Chaîne", "STRING"]]))
    assert index._variantes("chaine") == index._variantes("string") == frozenset({"chaine", "string"})
