"""Tests du diagnostic post hoc S6 (evaluation/diagnostic_s6.py) sur données synthétiques et bornes analytiques."""
import pandas as pd

from pfa08.evaluation.diagnostic_s6 import part_differente, prior_max_apres_reussite
from pfa08.knowledge_tracing.bkt import ParametresBKT


def test_prior_max_sous_le_seuil_pour_les_deux_a_priori():
    # Borne utilisée par l'explication : une réussite depuis m < 0,7 n'atteint pas 0,95.
    assert prior_max_apres_reussite(ParametresBKT(0.2, 0.15, 0.15, 0.1), 0.7) < 0.95
    assert prior_max_apres_reussite(ParametresBKT(0.1, 0.05, 0.3, 0.1), 0.7) < 0.95


def test_part_differente():
    base = {"variante": "v", "pas": 1, "profil": "p", "mode": "livre", "politique": "P2",
            "taux_reussite": 0.5, "taux_arret_premature": 0.0, "maitrisees_fin": 1}
    lignes = [{**base, "apprenant": i, "configuration": c, "faux_maitrises_fin": (i if c == "A" and i == 1 else 0)}
              for i in range(4) for c in ("A", "B")]
    assert part_differente(pd.DataFrame(lignes), "A", "B").iloc[0] == 0.25
