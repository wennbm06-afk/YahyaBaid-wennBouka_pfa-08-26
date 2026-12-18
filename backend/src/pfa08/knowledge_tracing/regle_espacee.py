"""Décision « compétence maîtrisée » par réussites espacées à difficulté contrôlée, sans estimation BKT (D_E).

Jalon : S8, étape C1 (18/12/2026), protocole S7 §2.2 (docs/protocole_s7.md, scellé le 16/12/2026 au commit 8632cdd,
avant ce code). Paramètres lus dans configs/evaluation_s7.yaml (clé regles.D_E et grille de la phase 2).

Règle D_E(n, d, e) : c est déclarée maîtrisée si, et seulement si :
  1. l'apprenant a au moins n réussites sur des exercices de c de difficulté >= d ;
  2. ces réussites sont espacées : entre deux réussites comptées, au moins e pas, c'est-à-dire un écart de rang
     >= e dans l'historique (tentatives de l'apprenant, toutes compétences confondues ; e = 5 laisse au moins
     quatre autres tentatives entre deux réussites comptées, protocole §2.2) ; comptage glouton, de la plus
     ancienne à la plus récente ;
  3. la dernière tentative sur c à difficulté >= d est une réussite (un échec récent retire la déclaration).
La règle ne lit que l'historique (exercice, réussite, rang) et la difficulté documentée des exercices : ni
l'estimation BKT (l'argument `maitrise` est accepté pour garder l'interface de RegleMaitrise, et ignoré), ni θ.
Un exercice absent des métadonnées compte comme un pas, mais jamais comme une tentative sur une compétence.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class RegleReussitesEspacees:
    """Règle D_E(n, d, e) du protocole S7.

    n : réussites comptées exigées ; difficulte_min : d ; espacement : e (écart minimal de rang entre deux
    réussites comptées) ; derniere_tentative_reussie : condition 3 (vraie dans le protocole).
    """
    n: int
    difficulte_min: int
    espacement: int
    derniere_tentative_reussie: bool = True

    def __post_init__(self) -> None:
        if self.n < 1 or self.difficulte_min < 1 or self.espacement < 1:
            raise ValueError("n, difficulte_min et espacement doivent valoir au moins 1")

    @classmethod
    def depuis_config(cls, regle: Mapping) -> RegleReussitesEspacees:
        """Construit la règle depuis une entrée de configs/evaluation_s7.yaml (type reussites_espacees)."""
        if regle.get("type", "reussites_espacees") != "reussites_espacees":
            raise ValueError(f"type de règle inattendu : {regle.get('type')}")
        return cls(int(regle["n"]), int(regle["difficulte_min"]), int(regle["espacement"]),
                   bool(regle.get("derniere_tentative_reussie", True)))

    @property
    def nom(self) -> str:
        return f"D_E({self.n}, {self.difficulte_min}, {self.espacement})"

    def reussites_comptees(self, historique: Iterable[tuple[str, bool]],
                           metadonnees: Mapping[str, tuple[str, int]]) -> dict[str, int]:
        """Nombre de réussites comptées (difficulté >= d, espacées de >= e rangs, glouton) par compétence."""
        compte: dict[str, int] = {}
        dernier_rang: dict[str, int] = {}
        for rang, (ex, correct) in enumerate(historique):
            if not correct or ex not in metadonnees:
                continue
            c, d = metadonnees[ex]
            if d < self.difficulte_min:
                continue
            if c not in dernier_rang or rang - dernier_rang[c] >= self.espacement:
                compte[c] = compte.get(c, 0) + 1
                dernier_rang[c] = rang
        return compte

    def derniere_tentative(self, historique: Iterable[tuple[str, bool]],
                           metadonnees: Mapping[str, tuple[str, int]]) -> dict[str, bool]:
        """Résultat de la dernière tentative à difficulté >= d, par compétence."""
        derniere: dict[str, bool] = {}
        for ex, correct in historique:
            if ex in metadonnees:
                c, d = metadonnees[ex]
                if d >= self.difficulte_min:
                    derniere[c] = bool(correct)
        return derniere

    def maitrisees(self, maitrise: Mapping[str, float], historique: Iterable[tuple[str, bool]],
                   metadonnees: Mapping[str, tuple[str, int]]) -> set[str]:
        """Compétences déclarées maîtrisées. maitrise (estimation BKT) est ignorée : la décision sort de BKT."""
        historique = list(historique)
        compte = self.reussites_comptees(historique, metadonnees)
        derniere = self.derniere_tentative(historique, metadonnees)
        return {c for c, k in compte.items()
                if k >= self.n and (not self.derniere_tentative_reussie or derniere.get(c, False))}
