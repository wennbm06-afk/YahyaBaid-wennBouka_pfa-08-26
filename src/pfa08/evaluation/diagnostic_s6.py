"""Diagnostic POST HOC de l'évaluation S6 — ajouté APRÈS lecture des résultats (journal du 03/12/2026).

Constat qui l'a motivé : K_a donne exactement les mêmes moyennes que K_ref (et K_ab que K_b) dans l'analyse
principale. Ce module ne change aucun verdict ; il vérifie qu'il ne s'agit pas d'un défaut et en donne la cause.
Contenu :
  * part_differente          : part des apprenants dont deux configurations donnent des résultats différents ;
  * prior_max_apres_reussite : prior le plus haut atteignable par UNE réussite depuis une maîtrise < m.
Explication testée : P1 et P2 visent la difficulté 1 si m < 0,4, au plus 2 si m < 0,7 (paliers de
configs/recommandation.yaml). Si une réussite depuis m < 0,7 ne peut pas porter le prior à 0,95, alors le seuil
n'est franchi qu'après une réussite proposée à m >= 0,7, donc à difficulté 3 (ou 2 si l'exercice de difficulté 3
vient d'être fait) : la preuve exigée par (a) est toujours déjà là, et la règle ne change aucune décision.
Formule : prior suivant après réussite depuis m = post + (1 - post) T, avec post = m (1 - S) / (m (1 - S) + (1 - m) G),
croissante en m, d'où la borne en m -> palier.
"""
from __future__ import annotations

import pandas as pd

from pfa08.knowledge_tracing.bkt import ParametresBKT
from pfa08.knowledge_tracing.etat import mettre_a_jour

CLE = ["variante", "pas", "profil", "apprenant", "mode", "politique"]
INDICATEURS = ["maitrisees_fin", "faux_maitrises_fin", "taux_reussite", "taux_arret_premature"]


def part_differente(df: pd.DataFrame, a: str, b: str) -> pd.Series:
    """Part des apprenants dont les indicateurs diffèrent entre les configurations a et b, par sous-ensemble.

    df : simulations de reports/s6/simulations.csv. Renvoie une série indexée par (variante, pas, mode, politique).
    """
    x = df[df.configuration == a].set_index(CLE)[INDICATEURS].sort_index()
    y = df[df.configuration == b].set_index(CLE)[INDICATEURS].sort_index()
    return (x != y).any(axis=1).groupby(level=["variante", "pas", "mode", "politique"]).mean()


def prior_max_apres_reussite(p: ParametresBKT, m: float) -> float:
    """Borne supérieure (atteinte quand la maîtrise tend vers m par valeurs inférieures) du prior après une réussite."""
    return mettre_a_jour(m, True, p).l_prior_suivant
