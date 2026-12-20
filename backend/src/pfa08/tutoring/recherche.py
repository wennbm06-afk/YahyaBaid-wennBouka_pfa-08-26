"""Recherche lexicale BM25 dans les passages du corpus, et couverture de la question (RAG-3).

BM25 (Robertson et Zaragoza) : score(q, p) = somme sur les termes t de q de
    idf(t) · f(t, p) · (k1 + 1) / (f(t, p) + k1 · (1 − b + b · |p| / longueur moyenne)),
avec idf(t) = ln(1 + (N − df(t) + 0,5) / (df(t) + 0,5)) ; k1 et b lus dans configs/rag.yaml.

Couverture, qui décide de l'abstention : part de l'idf des termes (distincts) de la question présents dans le
passage. Un terme absent de tout le corpus (« matplotlib », « couscous ») reçoit l'idf d'un terme de fréquence nulle,
le plus élevé : la couverture baisse, et le RAG s'abstient plutôt que de citer un passage sans rapport. Le résultat
est déterministe : à égalité de score, l'ordre du corpus départage.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

from pfa08.tutoring.corpus import Corpus, Passage
from pfa08.tutoring.texte import mots


@dataclass(frozen=True)
class Resultat:
    passage: Passage
    score: float         # score BM25
    couverture: float    # dans [0, 1]


class Index:
    """Index BM25 en mémoire, construit une fois pour un corpus et une configuration."""

    def __init__(self, corpus: Corpus, config: dict):
        self.corpus = corpus
        self.normalisation = config["normalisation"]
        self.k1, self.b = config["bm25"]["k1"], config["bm25"]["b"]
        self.frequences = [Counter(mots(p.titre + "\n" + p.texte, self.normalisation)) for p in corpus.passages]
        self.longueurs = [sum(f.values()) for f in self.frequences]
        self.longueur_moyenne = sum(self.longueurs) / len(self.longueurs)
        df = Counter(t for f in self.frequences for t in f)
        self.n = len(self.frequences)
        self.idf_termes = {t: self._idf(d) for t, d in df.items()}

    def _idf(self, df: int) -> float:
        return math.log(1 + (self.n - df + 0.5) / (df + 0.5))

    def idf(self, terme: str) -> float:
        """idf du terme ; un terme absent du corpus reçoit l'idf d'une fréquence nulle."""
        return self.idf_termes.get(terme, self._idf(0))

    def _score(self, termes: list[str], i: int) -> float:
        f, longueur = self.frequences[i], self.longueurs[i]
        total = 0.0
        for t in termes:
            if f[t]:
                norme = self.k1 * (1 - self.b + self.b * longueur / self.longueur_moyenne)
                total += self.idf(t) * f[t] * (self.k1 + 1) / (f[t] + norme)
        return total

    def rechercher(self, question: str, nombre: int) -> list[Resultat]:
        """Les `nombre` meilleurs passages, par score BM25 décroissant ; liste vide si la question n'a aucun terme."""
        termes = sorted(set(mots(question, self.normalisation)))
        if not termes:
            return []
        poids_total = sum(self.idf(t) for t in termes)
        scores = [(self._score(termes, i), i) for i in range(self.n)]
        scores.sort(key=lambda s: (-s[0], s[1]))
        resultats = []
        for score, i in scores[:nombre]:
            if score <= 0:
                break
            presents = sum(self.idf(t) for t in termes if self.frequences[i][t])
            resultats.append(Resultat(self.corpus.passages[i], score, presents / poids_total))
        return resultats
