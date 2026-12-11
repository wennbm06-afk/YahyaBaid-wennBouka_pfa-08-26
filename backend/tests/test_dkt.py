"""Tests de causalité DKT au niveau de la tentative (expertise S2-S3, §5 « Tester la causalité »).

Les tests utilisent un réseau non entraîné à poids aléatoires : la causalité est une propriété
de l'architecture et de l'encodage, pas de l'entraînement.
"""
import pandas as pd
import pytest
import torch

from pfa08.knowledge_tracing.dkt import DKT, Vocabulaire, construire_sequences, predire


def mini_df():
    # Apprenant 1 : 4 événements ; l'événement 30 est multi-compétences (101, 102, 103).
    # Apprenant 2 : 2 événements. Apprenant 3 : compétence inconnue (999).
    lignes = [
        (1, 10, 101, 1), (1, 20, 102, 0), (1, 30, 101, 1), (1, 30, 102, 1), (1, 30, 103, 1), (1, 40, 103, 0),
        (2, 50, 101, 0), (2, 60, 102, 1),
        (3, 70, 999, 1), (3, 80, 101, 0),
    ]
    return pd.DataFrame(lignes, columns=["user_id", "order_id", "skill_id", "correct"])


@pytest.fixture
def modele_vocab():
    torch.manual_seed(0)
    df = mini_df()
    vocab = Vocabulaire(min_apprenants=1).fit(df[df.user_id != 3])
    return DKT(vocab.taille, cache=8, dropout=0.0), vocab


def _pred(model, vocab, df):
    df = df.sort_values(["user_id", "order_id"], kind="mergesort")
    return predire(model, construire_sequences(df, vocab))


def test_vocabulaire_train_seulement_et_inconnue(modele_vocab):
    _, vocab = modele_vocab
    assert vocab(999) == 0 and vocab(101) > 0


def test_reponse_d_une_commande_multi_competences_ne_change_pas_ses_predictions(modele_vocab):
    model, vocab = modele_vocab
    df = mini_df()
    p1 = _pred(model, vocab, df)
    df2 = df.copy()
    df2.loc[df2.order_id == 30, "correct"] = 0          # on inverse la réponse de l'événement 30 (3 lignes)
    p2 = _pred(model, vocab, df2)
    for j in df.index[df.order_id <= 30]:                # événements 10, 20 et 30 : inchangés
        assert p1[j] == pytest.approx(p2[j], abs=1e-7)
    j40 = df.index[df.order_id == 40][0]
    assert p1[j40] != pytest.approx(p2[j40], abs=1e-7)   # l'événement suivant, lui, voit la réponse


def test_permutation_interne_d_une_commande_sans_effet(modele_vocab):
    model, vocab = modele_vocab
    df = mini_df()
    p1 = _pred(model, vocab, df)
    perm = df.iloc[[0, 1, 4, 2, 3, 5, 6, 7, 8, 9]]       # lignes de la commande 30 permutées
    perm = perm.copy()
    p2 = predire(model, construire_sequences(perm, vocab))   # pas de re-tri : l'ordre interne change
    for j in df.index:
        assert p1[j] == pytest.approx(p2[j], abs=1e-6)


def test_predictions_d_une_commande_issues_d_un_etat_commun(modele_vocab):
    model, vocab = modele_vocab
    df = mini_df()
    seqs = construire_sequences(df, vocab)
    X = torch.zeros(1, 4, 2 * vocab.taille)
    from pfa08.knowledge_tracing.dkt import _entrees
    X[0] = _entrees(seqs[0], vocab.taille)
    model.eval()
    with torch.no_grad():
        P = torch.sigmoid(model(X))[0, 2]                    # un seul vecteur pour l'événement 30
    p = _pred(model, vocab, df)
    for j, k in zip(df.index[df.order_id == 30], [101, 102, 103]):
        assert p[j] == pytest.approx(float(P[vocab(k)]), abs=1e-6)


def test_premier_evenement_independant_de_toute_reponse(modele_vocab):
    model, vocab = modele_vocab
    df = mini_df()
    df2 = df.copy(); df2["correct"] = 1 - df2["correct"]
    p1, p2 = _pred(model, vocab, df), _pred(model, vocab, df2)
    for u in (1, 2, 3):
        j = df.index[df.user_id == u][0]
        assert p1[j] == pytest.approx(p2[j], abs=1e-7)


def test_masque_de_remplissage_et_reinitialisation_entre_apprenants(modele_vocab):
    model, vocab = modele_vocab
    df = mini_df()
    seqs = construire_sequences(df, vocab)
    ensemble = predire(model, seqs, taille_lot=32)        # 3 apprenants dans un même lot (remplissage)
    for s in seqs:
        seul = predire(model, [s], taille_lot=1)          # apprenant seul, sans remplissage ni voisin
        for j, v in seul.items():
            assert ensemble[j] == pytest.approx(v, abs=1e-6)


def test_cible_incoherente_refusee(modele_vocab):
    _, vocab = modele_vocab
    df = mini_df()
    df.loc[3, "correct"] = 0                               # une ligne de la commande 30 contredit les autres
    with pytest.raises(ValueError):
        construire_sequences(df, vocab)
