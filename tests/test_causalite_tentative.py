"""Causalité au niveau de la tentative pour K0b et BKT (expertise S2-S3, §5).

Une commande multi-compétences produit plusieurs lignes. Modifier sa réponse, ou permuter l'ordre
interne de ses lignes, ne doit changer AUCUNE prédiction de cette commande ni des commandes antérieures.
"""
import numpy as np
import pandas as pd
import pytest

from pfa08.knowledge_tracing.baselines import compteurs_causaux
from pfa08.knowledge_tracing.bkt import BKT, ParametresBKT


def mini_df():
    lignes = [(1, 10, 101, 1), (1, 20, 102, 0), (1, 30, 101, 1), (1, 30, 102, 1), (1, 30, 103, 1),
              (1, 40, 101, 0), (1, 40, 103, 1)]
    return pd.DataFrame(lignes, columns=["user_id", "order_id", "skill_id", "correct"])


def predire_bkt(df):
    m = BKT()
    m.global_params = ParametresBKT(0.3, 0.1, 0.2, 0.1)
    m.params = {101: ParametresBKT(0.4, 0.2, 0.15, 0.1), 103: ParametresBKT(0.2, 0.3, 0.25, 0.05)}
    out = pd.Series(np.nan, index=df.index)
    for k, g in df.groupby("skill_id"):
        out.loc[g.index] = m.predire({k: [g["correct"].to_numpy()]})[k][0]
    return out


def predire_k0b_variables(df):
    d = compteurs_causaux(df)
    return d["succes_avant"].astype(float) * 10 + d["echecs_avant"]


@pytest.mark.parametrize("predicteur", [predire_bkt, predire_k0b_variables])
def test_changer_la_reponse_d_une_commande_ne_change_pas_ses_predictions(predicteur):
    df = mini_df()
    p1 = predicteur(df)
    df2 = df.copy()
    df2.loc[df2.order_id == 30, "correct"] = 0
    p2 = predicteur(df2)
    m = df.order_id <= 30
    np.testing.assert_allclose(p1[m], p2[m])
    assert not np.allclose(p1[df.order_id == 40], p2[df.order_id == 40])


@pytest.mark.parametrize("predicteur", [predire_bkt, predire_k0b_variables])
def test_permuter_les_lignes_d_une_commande_sans_effet(predicteur):
    df = mini_df()
    p1 = predicteur(df)
    perm = df.iloc[[0, 1, 4, 3, 2, 6, 5]]
    p2 = predicteur(perm).reindex(df.index)
    np.testing.assert_allclose(p1, p2)
