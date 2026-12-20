"""Tests du temps 2 du RAG (modèle local ; étape RAG-6, 20/12/2026), sans serveur Ollama : un faux client remplace le modèle.

Vérifié : adresse locale exigée (expertise S7, Q4), ce qui est envoyé au modèle (question et passages, jamais
l'identifiant de l'apprenant), garde-fou appliqué à la réponse du modèle, repli sur la réponse extractive si le
modèle est indisponible ou refusé, abstention inchangée (le modèle n'est pas appelé sous le seuil), interrupteur
modele.actif, et un serveur réellement arrêté traité comme « indisponible ».
"""
import copy
import socket

import pytest

from pfa08.tuteur.aide import charger_redacteur
from pfa08.tutoring.corpus import Corpus, Passage, lire_config
from pfa08.tutoring.modele import AdresseNonLocale, ClientOllama, ModeleIndisponible
from pfa08.tutoring.redaction import Redacteur, composer
from pfa08.tutoring.reponse import AssistantAide

CONFIG = lire_config()
CORPUS = Corpus("doc", "1.0", (Passage("a#1", "Les boucles", "La boucle for parcourt une liste.\n\nExemple."),
                               Passage("b#2", "Les fonctions", "On définit une fonction avec def.")))


class FauxClient:
    def __init__(self, reponse=None, panne=False):
        self.reponse, self.panne, self.appels = reponse, panne, []

    def generer(self, consigne, texte, jetons_max):
        self.appels.append((consigne, texte, jetons_max))
        if self.panne:
            raise ModeleIndisponible("arrêté")
        return self.reponse


def _assistant(client, proteges=()):
    return AssistantAide(CONFIG, CORPUS, textes_proteges=proteges, seuil=0.1,
                         redacteur=Redacteur(CONFIG["modele"], client))


def _config_modele(**changements):
    return {**copy.deepcopy(CONFIG["modele"]), **changements}


def test_adresse_non_locale_refusee():
    for url in ("http://exemple.org:11434", "https://api.service-externe.com", "http://192.168.1.10:11434"):
        with pytest.raises(AdresseNonLocale):
            ClientOllama(_config_modele(url=url))
    ClientOllama(_config_modele(url="http://127.0.0.1:11434"))


def test_nom_du_modele_obligatoire():
    with pytest.raises(ValueError):
        ClientOllama(_config_modele(nom=None))


def test_ce_qui_est_envoye_au_modele():
    consigne, texte = composer(CONFIG["modele"], "Comment marche la boucle for ?", "indice", list(CORPUS.passages))
    assert CONFIG["modele"]["consignes_niveau"]["indice"] in consigne
    assert "[a#1] Les boucles" in texte and "[b#2] Les fonctions" in texte
    assert texte.endswith("Question de l'élève : Comment marche la boucle for ?")


def test_reponse_redigee_par_le_modele_avec_les_memes_citations():
    client = FauxClient("Une boucle for parcourt les éléments d'une liste.")
    r = _assistant(client).repondre("boucle for liste", "explication")
    assert (r.source, r.repli, r.abstention) == ("modele", None, False)
    assert r.reponse == client.reponse and [c.passage_id for c in r.citations] == ["a#1", "b#2"][:len(r.citations)]
    assert "alice" not in client.appels[0][1]                    # aucun identifiant d'apprenant n'est transmis
    assert client.appels[0][2] == CONFIG["modele"]["jetons_max"]["explication"]


def test_garde_fou_sur_la_reponse_du_modele():
    solution = "def total(valeurs):\n    return sum(valeurs)\n"
    client = FauxClient("Voici la solution :\n    return sum(valeurs)")
    r = _assistant(client, [solution]).repondre("boucle for liste", "correction")
    assert (r.source, r.repli, r.abstention) == ("extrait", "garde_fou", False)
    assert "sum(valeurs)" not in r.reponse


def test_repli_si_le_modele_est_indisponible():
    r = _assistant(FauxClient(panne=True)).repondre("boucle for liste", "indice")
    assert (r.source, r.repli, r.abstention) == ("extrait", "indisponible", False)
    assert "« Les boucles » (a#1)" in r.reponse


def test_modele_non_appele_en_cas_d_abstention():
    client = FauxClient("ne doit pas servir")
    r = _assistant(client).repondre("matplotlib pandas numpy", "explication")
    assert r.abstention and not client.appels


def test_interrupteur_actif():
    assert charger_redacteur({**CONFIG, "modele": _config_modele(actif=False)}) is None
    assert isinstance(charger_redacteur({**CONFIG, "modele": _config_modele(actif=True)}), Redacteur)


def test_serveur_arrete_donne_indisponible():
    with socket.socket() as s:                  # port libre, sur lequel personne n'écoute
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    client = ClientOllama(_config_modele(url=f"http://127.0.0.1:{port}", delai_s=5))
    with pytest.raises(ModeleIndisponible):
        client.generer("consigne", "texte", 10)
