"""Décision « compétence maîtrisée » à partir de la probabilité BKT et, si demandé, d'une preuve difficile.

Jalon : S6, correctif (a) (docs/protocole_s6.md §3.1, protocole scellé au commit 59cc427).
Contenu :
  * PreuveDifficile : exigence d'au moins `reussites_min` réussite(s) à un exercice de difficulté >= `difficulte_min` ;
  * RegleMaitrise   : seuil sur la probabilité + preuve facultative ; renvoie l'ensemble des compétences maîtrisées.

Règle (protocole §3.1) :
    maîtrisée(c)  <=>  m(c) >= seuil   ET   [si preuve exigée]  #{réussites sur c à difficulté >= d_min} >= n_min
où m(c) est le prior BKT (probabilité AVANT la prochaine réponse) et où les réussites sont comptées sur tout
l'historique, à n'importe quel moment (pas seulement après avoir atteint le seuil).
Sans preuve exigée, la règle est exactement celle de S5 (seuil seul) : c'est la valeur par défaut, pour que S5
et le démonstrateur restent inchangés.

La règle ne modifie PAS la probabilité BKT : elle ne change que la décision. Elle ne dépend que de types simples
(identifiants, difficultés), donc ni de la recommandation ni de l'API.
"""
from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class PreuveDifficile:
    """Exigence de preuve du correctif (a).

    difficulte_min : difficulté minimale d'un exercice pour qu'une réussite compte comme preuve (2 dans le protocole) ;
    reussites_min  : nombre minimal de telles réussites sur la compétence (1 dans le protocole).
    """
    difficulte_min: int
    reussites_min: int

    def __post_init__(self) -> None:
        if self.difficulte_min < 1 or self.reussites_min < 1:
            raise ValueError("difficulte_min et reussites_min doivent valoir au moins 1")


@dataclass(frozen=True)
class RegleMaitrise:
    """Règle de décision de la maîtrise : seuil sur la probabilité, plus preuve difficile facultative.

    seuil  : probabilité minimale (0,95 en S5 et en S6) ;
    preuve : None pour la règle de S5 (seuil seul), PreuveDifficile pour le correctif (a).
    """
    seuil: float
    preuve: PreuveDifficile | None = None

    def __post_init__(self) -> None:
        if not 0 < self.seuil <= 1:
            raise ValueError("le seuil de maîtrise doit être dans ]0, 1]")

    @classmethod
    def depuis_config(cls, seuil: float, preuve: Mapping[str, int] | None) -> RegleMaitrise:
        """Construit la règle depuis la configuration (clé `preuve_difficile` de configs/evaluation_s6.yaml).

        preuve : {"difficulte_min": int, "reussites_min": int} ou None (règle de S5).
        """
        return cls(seuil, PreuveDifficile(**preuve) if preuve is not None else None)

    def preuves(self, historique: Iterable[tuple[str, bool]],
                metadonnees: Mapping[str, tuple[str, int]]) -> Counter[str]:
        """Compte, par compétence, les réussites à un exercice de difficulté >= difficulte_min.

        historique  : (exercice_id, correct), dans n'importe quel ordre (l'ordre n'importe pas pour la règle) ;
        metadonnees : exercice_id -> (compétence, difficulté).
        Un exercice absent des métadonnées est ignoré : sans difficulté connue, il ne peut pas servir de preuve.
        Sans preuve exigée, renvoie un compteur vide.
        """
        if self.preuve is None:
            return Counter()
        compte: Counter[str] = Counter()
        for ex, correct in historique:
            if correct and ex in metadonnees:
                competence, difficulte = metadonnees[ex]
                if difficulte >= self.preuve.difficulte_min:
                    compte[competence] += 1
        return compte

    def maitrisees(self, maitrise: Mapping[str, float], historique: Iterable[tuple[str, bool]],
                   metadonnees: Mapping[str, tuple[str, int]]) -> set[str]:
        """Ensemble des compétences maîtrisées selon la règle.

        maitrise    : probabilité de maîtrise par compétence (prior BKT, avant la prochaine réponse) ;
        historique  : (exercice_id, correct) de l'apprenant ;
        metadonnees : exercice_id -> (compétence, difficulté).
        """
        au_seuil = {c for c, p in maitrise.items() if p >= self.seuil}
        if self.preuve is None:
            return au_seuil
        compte = self.preuves(historique, metadonnees)
        return {c for c in au_seuil if compte[c] >= self.preuve.reussites_min}
