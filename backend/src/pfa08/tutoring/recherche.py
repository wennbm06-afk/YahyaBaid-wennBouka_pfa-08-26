"""Recherche lexicale BM25 dans les passages du corpus, et couverture de la question (RAG-3).

BM25 (Robertson et Zaragoza) : score(q, p) = somme sur les termes t de q de
    idf(t) · f(t, p) · (k1 + 1) / (f(t, p) + k1 · (1 − b + b · |p| / longueur moyenne)),
avec idf(t) = ln(1 + (N − df(t) + 0,5) / (df(t) + 0,5)) ; k1 et b lus dans configs/rag.yaml.

Couverture, qui décide de l'abstention : part de l'idf des termes (distincts) de la question présents dans le
passage. Un terme absent de tout le corpus (« matplotlib », « couscous ») reçoit l'idf d'un terme de fréquence nulle,
le plus élevé : la couverture baisse, et le RAG s'abstient plutôt que de citer un passage sans rapport. Le résultat
est déterministe : à égalité de score, l'ordre du corpus départage.

RAG-8 (20/12/2026), deux options de configs/rag.yaml (section recherche), neutres à leur valeur par défaut :
  * poids_titre : les termes du titre d'un passage comptent poids_titre fois (1 : comportement de RAG-3) ;
  * synonymes (actif, groupes) : un terme de la question est trouvé dans un passage si lui OU un terme de son groupe y
    figure (ex. « longueur » et « len », « fichier » et « file » pour les sections restées en anglais). Le score
    retient la meilleure contribution du groupe ; la couverture compte le terme de la question (son idf) comme présent.

RAG-9 (22/12/2026), recherche par le sens (tutoring/sens.py), section recherche.sens, neutre à poids 0 :
  score combiné = (1 − poids) · BM25 / BM25 maximal + poids · (cos − cos minimal) / (cos maximal − cos minimal),
  les extrêmes étant pris sur tous les passages pour cette question. À poids 0 (ou sans index de sens), le
  classement et les passages renvoyés sont exactement ceux de BM25 seul. La similarité cosinus du passage est
  renvoyée avec lui : AssistantAide s'en sert pour un second seuil d'abstention (recherche.sens.seuil_similarite).
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

from pfa08.tutoring.corpus import Corpus, Passage
from pfa08.tutoring.sens import IndexSens
from pfa08.tutoring.texte import mots


@dataclass(frozen=True)
class Resultat:
    passage: Passage
    score: float         # score BM25 (RAG-9 : score combiné si le poids du sens est non nul)
    couverture: float    # dans [0, 1]
    similarite: float = 0.0  # similarité cosinus question-passage (RAG-9) ; 0 sans recherche par le sens


class Index:
    """Index BM25 en mémoire, construit une fois pour un corpus et une configuration."""

    def __init__(self, corpus: Corpus, config: dict, sens: IndexSens | None = None):
        self.corpus = corpus
        self.sens = sens
        self.poids_sens = (config["recherche"].get("sens") or {}).get("poids", 0.0) if sens is not None else 0.0
        self.normalisation = config["normalisation"]
        self.k1, self.b = config["bm25"]["k1"], config["bm25"]["b"]
        poids_titre = config["recherche"].get("poids_titre", 1)
        self.frequences = [self._frequences(p, poids_titre) for p in corpus.passages]
        self.longueurs = [sum(f.values()) for f in self.frequences]
        self.longueur_moyenne = sum(self.longueurs) / len(self.longueurs)
        df = Counter(t for f in self.frequences for t in f)
        self.n = len(self.frequences)
        self.idf_termes = {t: self._idf(d) for t, d in df.items()}
        self.groupes = self._groupes(config["recherche"].get("synonymes") or {})

    def _frequences(self, passage: Passage, poids_titre: int) -> Counter:
        frequences = Counter(mots(passage.texte, self.normalisation))
        for terme in mots(passage.titre, self.normalisation):
            frequences[terme] += poids_titre
        return frequences

    def _groupes(self, synonymes: dict) -> dict[str, frozenset[str]]:
        """Terme normalisé -> son groupe de synonymes (termes normalisés) ; vide si l'option est inactive."""
        groupes: dict[str, frozenset[str]] = {}
        if not synonymes.get("actif"):
            return groupes
        for groupe in synonymes["groupes"]:
            termes = frozenset(t for mot in groupe for t in mots(mot, self.normalisation))
            for t in termes:
                groupes[t] = groupes.get(t, frozenset()) | termes
        return groupes

    def _variantes(self, terme: str) -> frozenset[str]:
        return self.groupes.get(terme, frozenset((terme,)))

    def _idf(self, df: int) -> float:
        return math.log(1 + (self.n - df + 0.5) / (df + 0.5))

    def idf(self, terme: str) -> float:
        """idf du terme ; un terme absent du corpus reçoit l'idf d'une fréquence nulle."""
        return self.idf_termes.get(terme, self._idf(0))

    def _score(self, termes: list[str], i: int) -> float:
        f, longueur = self.frequences[i], self.longueurs[i]
        norme = self.k1 * (1 - self.b + self.b * longueur / self.longueur_moyenne)
        total = 0.0
        for t in termes:
            contributions = [self.idf(v) * f[v] * (self.k1 + 1) / (f[v] + norme) for v in self._variantes(t) if f[v]]
            total += max(contributions, default=0.0)
        return total

    def rechercher(self, question: str, nombre: int) -> list[Resultat]:
        """Les `nombre` meilleurs passages, par score BM25 décroissant ; liste vide si la question n'a aucun terme."""
        termes = sorted(set(mots(question, self.normalisation)))
        if not termes:
            return []
        poids_total = sum(self.idf(t) for t in termes)
        bm25 = [self._score(termes, i) for i in range(self.n)]
        cosinus = self.sens.similarites(question) if self.sens is not None else [0.0] * self.n
        if self.poids_sens > 0:
            scores = [(s, i) for i, s in enumerate(self._combiner(bm25, cosinus))]
        else:
            scores = [(s, i) for i, s in enumerate(bm25) if s > 0]   # BM25 seul : un passage sans terme commun est exclu
        scores.sort(key=lambda s: (-s[0], s[1]))
        resultats = []
        for score, i in scores[:nombre]:
            presents = sum(self.idf(t) for t in termes if any(self.frequences[i][v] for v in self._variantes(t)))
            resultats.append(Resultat(self.corpus.passages[i], score, presents / poids_total, cosinus[i]))
        return resultats

    def _combiner(self, bm25: list[float], cosinus: list[float]) -> list[float]:
        """Score combiné (voir l'en-tête) : les deux scores ramenés à [0, 1] sur les passages, puis pondérés."""
        haut = max(bm25)
        bas_c, haut_c = min(cosinus), max(cosinus)
        ecart_c = haut_c - bas_c
        return [(1 - self.poids_sens) * (b / haut if haut > 0 else 0.0)
                + self.poids_sens * ((c - bas_c) / ecart_c if ecart_c > 0 else 0.0)
                for b, c in zip(bm25, cosinus)]
