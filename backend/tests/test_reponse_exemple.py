"""Tests de l'exemple joint à son annonce dans la réponse d'aide (UI-7, 22/12/2026).

Un paragraphe retenu qui finit par « : » est suivi du bloc de code qui le suit dans le passage ; sans l'option
(reponse.joindre_exemple_annonce), le comportement d'avant est gardé ; le garde-fou s'applique toujours.
"""
from __future__ import annotations

import copy

from pfa08.tutoring.corpus import Corpus, Passage, lire_config
from pfa08.tutoring.reponse import AssistantAide

TEXTE = ("Le signe égal sert à affecter une valeur à une variable :\n\n   >>> largeur = 20\n   >>> largeur\n   20\n\n"
         "Autre paragraphe sans rapport.")
CORPUS = Corpus("doc", "1.0", (Passage("a#1", "Les variables", TEXTE),))


def _assistant(joindre: bool, proteges=()) -> AssistantAide:
    config = copy.deepcopy(lire_config())
    config["reponse"]["joindre_exemple_annonce"] = joindre
    config["reponse"]["niveaux"]["indice"]["paragraphes"] = 1
    return AssistantAide(config, CORPUS, textes_proteges=proteges, seuil=0.0)


def test_exemple_annonce_joint():
    r = _assistant(True).repondre("affecter une valeur à une variable", "indice")
    assert not r.abstention and ">>> largeur = 20" in r.reponse and "Autre paragraphe" not in r.reponse


def test_sans_option_comportement_d_avant():
    r = _assistant(False).repondre("affecter une valeur à une variable", "indice")
    assert ">>> largeur" not in r.reponse


def test_garde_fou_sur_l_exemple_joint():
    r = _assistant(True, proteges=[">>> largeur = 20"]).repondre("affecter une valeur à une variable", "indice")
    assert r.abstention and r.refus_garde_fou
