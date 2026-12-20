"""Corpus du RAG : lecture du manifeste, contrôle des empreintes, découpage en passages identifiés (RAG-3).

Un passage est le texte compris entre un titre numéroté souligné du format texte de Sphinx (« 4.9.1. Titre » suivi
d'une ligne de =, -, *, ...) et le titre numéroté suivant, de n'importe quel niveau. Son identifiant est
« fichier#numéro » (ex. controlflow#4.9.1) : stable pour une version donnée du tutoriel, lisible, et le même que
celui du jeu d'évaluation. Un titre indenté (sortie d'exemple dans un bloc de code) n'est jamais un titre.
Refus explicite si un fichier ne correspond pas à son empreinte : le RAG ne cite que ce qui a été inventorié.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from pfa08.chemins import RACINE_BACKEND

TITRE = re.compile(r"(\d+(?:\.\d+)*)\.\s+(\S.*)")


class CorpusAltere(Exception):
    """Un fichier du corpus ne correspond pas au manifeste (taille ou empreinte SHA-256)."""


@dataclass(frozen=True)
class Passage:
    passage_id: str      # « fichier#numéro »
    titre: str           # titre de la section, sans son numéro
    texte: str           # texte de la section, titre exclu


@dataclass(frozen=True)
class Corpus:
    document: str        # nom du document (manifeste), cité dans chaque réponse
    version: str         # version du document (manifeste)
    passages: tuple[Passage, ...]


def lire_config(chemin: Path | None = None) -> dict:
    """Configuration du RAG (configs/rag.yaml par défaut)."""
    chemin = chemin or RACINE_BACKEND / "configs/rag.yaml"
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))


def _controler(dossier: Path, entree: dict) -> bytes:
    octets = (dossier / entree["fichier"]).read_bytes()
    if len(octets) != entree["octets"] or hashlib.sha256(octets).hexdigest() != entree["sha256"]:
        raise CorpusAltere(f"{entree['fichier']} ne correspond pas au manifeste")
    return octets


def decouper(nom: str, texte: str, soulignement: str) -> list[Passage]:
    """Passages d'un fichier texte de Sphinx ; le texte situé avant le premier titre numéroté est ignoré, et une
    section sans texte propre (titre de chapitre aussitôt suivi d'un titre de section) ne donne pas de passage."""
    motif = re.compile(f"[{re.escape(soulignement)}]{{3,}}")
    lignes = texte.splitlines()
    debuts = []                                   # (indice de la ligne de titre, numéro, titre)
    for i in range(len(lignes) - 1):
        m = TITRE.fullmatch(lignes[i])            # fullmatch sur la ligne brute : un titre n'est pas indenté
        if m and motif.fullmatch(lignes[i + 1].strip()):
            debuts.append((i, m.group(1), m.group(2).strip()))
    passages = []
    for k, (i, numero, titre) in enumerate(debuts):
        fin = debuts[k + 1][0] if k + 1 < len(debuts) else len(lignes)
        corps = "\n".join(lignes[i + 2:fin]).strip()
        if corps:                                 # titre de chapitre aussitôt suivi d'une section : rien à citer
            passages.append(Passage(f"{nom}#{numero}", titre, corps))
    return passages


def charger_corpus(config: dict | None = None) -> Corpus:
    """Lit le manifeste, contrôle chaque fichier indexé, puis découpe les textes en passages."""
    config = config or lire_config()
    dossier = RACINE_BACKEND / config["corpus"]["dossier"]
    manifeste = yaml.safe_load((dossier / "manifeste.yaml").read_text(encoding="utf-8"))
    exclus = set(config["corpus"]["fichiers_exclus"])
    passages: list[Passage] = []
    for entree in manifeste["textes"]:
        chemin = Path(entree["fichier"])
        if chemin.name in exclus:
            continue
        texte = _controler(dossier, entree).decode("utf-8")
        passages += decouper(chemin.stem, texte, config["decoupage"]["caracteres_soulignement"])
    return Corpus(manifeste["document"], str(manifeste["version"]), tuple(passages))
