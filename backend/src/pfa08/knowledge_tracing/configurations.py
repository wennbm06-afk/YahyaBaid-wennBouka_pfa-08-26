"""Configurations du suivi comparées en S6 : a priori BKT + règle de décision de la maîtrise.

Jalon : S6, correctif (b) (a priori prudents) et combinaison avec (a) — docs/protocole_s6.md §3, protocole scellé
au commit 59cc427. Les valeurs ne sont PAS dans ce code : elles sont lues dans configs/evaluation_s6.yaml (clé
`configurations`), fichier scellé.
Contenu :
  * ConfigurationSuivi      : nom, a priori BKT, règle de maîtrise ;
  * valider_apriori         : contrôle des a priori (probabilités dans ]0, 1[, 1 - S > G) ;
  * charger_configurations  : dictionnaire {nom: ConfigurationSuivi} depuis la configuration d'évaluation.

Rappel (protocole §3) : K_ref = S5 ; K_a = S5 + preuve difficile ; K_b = a priori prudents ; K_ab = les deux.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from pfa08.knowledge_tracing.bkt import ParametresBKT
from pfa08.knowledge_tracing.regle_maitrise import RegleMaitrise


@dataclass(frozen=True)
class ConfigurationSuivi:
    """Une configuration du suivi : a priori BKT (L0, T, G, S) et règle « maîtrisée » (seuil, preuve facultative)."""
    nom: str
    apriori: ParametresBKT
    regle: RegleMaitrise


def valider_apriori(p: ParametresBKT) -> None:
    """Vérifie que des a priori BKT sont utilisables ; lève ValueError sinon.

    Hypothèses vérifiées : L0, T, G, S sont des probabilités strictement entre 0 et 1, et 1 - S > G, c'est-à-dire
    qu'une réussite est plus probable si la compétence est maîtrisée que si elle ne l'est pas. Sinon, une réussite
    ferait BAISSER la maîtrise (posterior = L(1 - S) / p_t < L dès que 1 - S < G) : modèle dégénéré.
    """
    for nom, v in (("L0", p.L0), ("T", p.T), ("G", p.G), ("S", p.S)):
        if not 0 < v < 1:
            raise ValueError(f"a priori BKT {nom} = {v} hors de ]0, 1[")
    if not 1 - p.S > p.G:
        raise ValueError(f"a priori BKT dégénérés : 1 - S = {1 - p.S} <= G = {p.G}")


def charger_configurations(cfg_eval: Mapping) -> dict[str, ConfigurationSuivi]:
    """Construit les configurations du suivi à partir de configs/evaluation_s6.yaml.

    cfg_eval : contenu du fichier (clés `seuil_maitrise` et `configurations`, chaque configuration ayant
               `apriori` = {L0, T, G, S} et `preuve_difficile` = {difficulte_min, reussites_min} ou null).
    Renvoie {nom: ConfigurationSuivi}, dans l'ordre du fichier. Toutes partagent le seuil de maîtrise.
    """
    seuil = float(cfg_eval["seuil_maitrise"])
    res: dict[str, ConfigurationSuivi] = {}
    for nom, c in cfg_eval["configurations"].items():
        apriori = ParametresBKT(**{k: float(c["apriori"][k]) for k in ("L0", "T", "G", "S")})
        valider_apriori(apriori)
        res[nom] = ConfigurationSuivi(nom, apriori, RegleMaitrise.depuis_config(seuil, c["preuve_difficile"]))
    return res
