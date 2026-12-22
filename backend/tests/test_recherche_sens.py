"""Tests de la recherche par le sens de RAG-9 (22/12/2026), sans le vrai modèle.

Un encodeur factice remplace le modèle : il projette un texte sur trois « notions » selon des mots-clés, ce qui
suffit à vérifier la combinaison des scores, le second seuil d'abstention, le cache des vecteurs et le chargement
conditionnel. Le vrai modèle est mesuré sur le jeu v3 (scripts/evaluer_rag.py), pas ici. Corpus synthétiques.
"""
import copy

import pytest

torch = pytest.importorskip("torch")

from pfa08.tuteur.aide import charger_sens  # noqa: E402
from pfa08.tutoring.corpus import Corpus, Passage, lire_config  # noqa: E402
from pfa08.tutoring.recherche import Index  # noqa: E402
from pfa08.tutoring.reponse import AssistantAide  # noqa: E402
from pfa08.tutoring.sens import IndexSens  # noqa: E402

CONFIG = lire_config()
NOTIONS = (("variable", "affecter", "valeur", "nom"), ("boucle", "répéter", "for"), ("fichier", "disque", "open"))


class EncodeurFactice:
    """Vecteur = présence de chaque notion (mots-clés), plus un fond constant ; normalisé comme le vrai."""

    torch = torch

    def __init__(self):
        self.appels = 0

    def encoder(self, textes, prefixe):
        self.appels += 1
        lignes = [[sum(m in t.lower() for m in notion) for notion in NOTIONS] + [0.1] for t in textes]
        return torch.nn.functional.normalize(torch.tensor(lignes, dtype=torch.float32), dim=-1)


def _corpus(*passages):
    return Corpus("doc", "1.0", tuple(Passage(i, t, x) for i, t, x in passages))


CORPUS = _corpus(("intro#3.1", "Les nombres", "Le signe égal sert à affecter une valeur à une variable."),
                 ("ctrl#4.2", "Boucles", "La boucle for parcourt une séquence pour répéter une action."),
                 ("io#7.2", "Fichiers", "La fonction open ouvre un fichier sur le disque."))


def _config(tmp_path, poids=0.0, seuil_similarite=0.0):
    config = copy.deepcopy(CONFIG)
    config["recherche"]["sens"].update(poids=poids, seuil_similarite=seuil_similarite, cache=str(tmp_path))
    return config


def _sens(config, encodeur=None):
    return IndexSens(CORPUS, config["recherche"]["sens"], encodeur or EncodeurFactice())


def test_poids_nul_identique_a_la_recherche_par_mots(tmp_path):
    config = _config(tmp_path, poids=0.0)
    sans = Index(CORPUS, config).rechercher("ouvrir un fichier", 3)
    avec = Index(CORPUS, config, _sens(config)).rechercher("ouvrir un fichier", 3)
    assert [(r.passage.passage_id, r.score, r.couverture) for r in avec] == \
        [(r.passage.passage_id, r.score, r.couverture) for r in sans]


def test_le_sens_trouve_un_passage_sans_mot_commun_decisif(tmp_path):
    # « créer » n'est pas dans le passage attendu : par les mots seuls, aucun passage ne partage « creer ».
    question = "comment créer une variable nommée"
    config = _config(tmp_path, poids=1.0)
    resultats = Index(CORPUS, config, _sens(config)).rechercher(question, 3)
    assert resultats[0].passage.passage_id == "intro#3.1"
    assert resultats[0].similarite > resultats[1].similarite


def test_seuil_de_similarite_provoque_l_abstention(tmp_path):
    config = _config(tmp_path, poids=1.0, seuil_similarite=0.99)
    assistant = AssistantAide(config, CORPUS, seuil=0.0, sens=_sens(config))
    reponse = assistant.repondre("quelle est la capitale du Canada", "rappel")
    assert reponse.abstention and reponse.similarite < 0.99


def test_sans_index_de_sens_le_seuil_de_similarite_est_ignore(tmp_path):
    config = _config(tmp_path, poids=1.0, seuil_similarite=0.99)
    assistant = AssistantAide(config, CORPUS, seuil=0.0)
    assert assistant.seuil_sens == 0.0
    assert not assistant.repondre("ouvrir un fichier", "rappel").abstention


def test_vecteurs_du_corpus_gardes_en_cache(tmp_path):
    config = _config(tmp_path, poids=1.0)
    premier = EncodeurFactice()
    _sens(config, premier)
    second = EncodeurFactice()
    index = _sens(config, second)
    assert premier.appels >= 1 and second.appels == 0          # vecteurs du corpus relus depuis le cache
    index.similarites("une boucle")
    index.similarites("une boucle")
    assert second.appels == 1                                   # même question : encodée une seule fois


def test_modele_charge_seulement_si_la_configuration_s_en_sert(tmp_path):
    assert charger_sens(_config(tmp_path), CORPUS) is None
