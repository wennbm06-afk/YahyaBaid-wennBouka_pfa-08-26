"""Mini-cours montrés avant un exercice : étapes tirées mot pour mot du tutoriel officiel (COURS-1, 22/12/2026).

Rôle : lire cours/mini_cours.yaml (chemin dans configs/demonstrateur.yaml, section « cours ») et contrôler que chaque
étape est bien une citation de son passage du corpus (pfa08/tutoring/corpus.py) :
  * texte : se retrouve dans le passage, les espaces et retours à la ligne près ;
  * code : ses lignes sont des lignes consécutives du passage, à la même indentation relative.
Un mini-cours qui ne cite pas fidèlement le tutoriel empêche le démarrage (CoursNonConforme) : rien n'est inventé.
Ce module ne lit ni n'écrit l'état de l'apprenant : regarder un mini-cours ne change aucune estimation BKT.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from pfa08.chemins import RACINE_BACKEND
from pfa08.tutoring.corpus import Corpus


class CoursNonConforme(Exception):
    """Une étape cite un passage absent du corpus, ou un texte ou un code qui ne s'y retrouve pas."""


@dataclass(frozen=True)
class EtapeCours:
    passage_id: str           # « fichier#section » du tutoriel
    titre_section: str        # titre de la section citée (tiré du corpus)
    texte: str | None         # phrase citée, espaces normalisés
    code: str | None          # exemple cité, lignes telles quelles


@dataclass(frozen=True)
class MiniCours:
    competence_id: str
    etapes: tuple[EtapeCours, ...]


def _espaces(texte: str) -> str:
    return re.sub(r"\s+", " ", texte).strip()


def _code_dans(code: str, passage: str) -> bool:
    """Vrai si les lignes du code sont des lignes consécutives du passage, avec un même retrait ajouté à toutes."""
    lignes = code.rstrip("\n").split("\n")
    source = passage.split("\n")
    for debut in range(len(source) - len(lignes) + 1):
        premiere = source[debut]
        retrait = len(premiere) - len(premiere.lstrip(" ")) - (len(lignes[0]) - len(lignes[0].lstrip(" ")))
        if retrait < 0:
            continue
        if all(source[debut + k].rstrip() == (" " * retrait + ligne).rstrip() if ligne.strip() else not source[debut + k].strip()
               for k, ligne in enumerate(lignes)):
            return True
    return False


def charger_cours(corpus: Corpus, chemin: Path) -> dict[str, MiniCours]:
    """Mini-cours par compétence, contrôlés contre le corpus.

    Lève : CoursNonConforme si une étape ne cite pas fidèlement son passage, ou n'a ni texte ni code.
    """
    donnees = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    passages = {p.passage_id: p for p in corpus.passages}
    cours: dict[str, MiniCours] = {}
    for cid, etapes in donnees["competences"].items():
        resultat = []
        for e in etapes:
            passage = passages.get(e["passage"])
            if passage is None:
                raise CoursNonConforme(f"{cid} : passage inconnu {e['passage']}")
            texte, code = e.get("texte"), e.get("code")
            if not texte and not code:
                raise CoursNonConforme(f"{cid} : étape de {e['passage']} sans texte ni code")
            if texte and _espaces(texte) not in _espaces(passage.texte):
                raise CoursNonConforme(f"{cid} : texte absent de {e['passage']} : {texte[:60]}")
            if code and not _code_dans(code, passage.texte):
                raise CoursNonConforme(f"{cid} : code absent de {e['passage']} : {code.splitlines()[0]}")
            resultat.append(EtapeCours(passage.passage_id, passage.titre, _espaces(texte) if texte else None,
                                       code.rstrip("\n") if code else None))
        cours[cid] = MiniCours(cid, tuple(resultat))
    return cours


def chemin_cours(configuration: dict) -> Path:
    """Chemin du fichier des mini-cours, lu dans la configuration du démonstrateur."""
    return RACINE_BACKEND / configuration["cours"]["fichier"]
