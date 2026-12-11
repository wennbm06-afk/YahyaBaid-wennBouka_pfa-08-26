"""Tests du nettoyage et de la partition par apprenant (R3, R4) sur un jeu miniature."""
import numpy as np
import pandas as pd

from pfa08.data.assistments import ajouter_opportunite, nettoyer, partitionner_apprenants, verifier_partition


def mini():
    return pd.DataFrame({
        "order_id": [5, 3, 3, 4, 9, 8, 7, 10],
        "user_id": [1, 1, 1, 1, 2, 2, 2, 3],
        "problem_id": [10, 11, 11, 12, 10, 13, 14, 15],
        "skill_id": [100, 100, 100, np.nan, 100, 200, 200, 100],
        "skill_name": ["a", "a", "a", None, "a", "b", "b", "a"],
        "correct": [1, 0, 0, 1, 1, 0, 1, 1],
        "original": [1, 1, 1, 1, 1, 0, 1, 1],
        "attempt_count": [1] * 8,
        "hint_count": [0] * 8,
    })


def test_nettoyage_regles():
    d, journal = nettoyer(mini())
    assert d["skill_id"].notna().all()                       # skill manquant supprimé
    assert not d.duplicated(["order_id", "skill_id"]).any()  # doublon (3,100) supprimé
    assert 8 not in d["order_id"].values                     # étayage original=0 supprimé
    assert [e["etape"] for e in journal][0] == "brut"


def test_tri_chronologique_par_apprenant():
    d, _ = nettoyer(mini())
    for _, g in d.groupby("user_id"):
        assert g["order_id"].is_monotonic_increasing
    assert d[d.user_id == 1]["order_id"].tolist() == [3, 5]


def test_opportunite():
    d, _ = nettoyer(mini())
    d = ajouter_opportunite(d)
    assert d[(d.user_id == 1) & (d.skill_id == 100)]["opportunite"].tolist() == [1, 2]


def test_partition_disjointe_et_complete():
    ids = np.arange(1000)
    parts = partitionner_apprenants(ids, (0.7, 0.15, 0.15), 42)
    assert verifier_partition(parts, ids) == []
    assert len(parts["train"]) == 700 and len(parts["val"]) == 150 and len(parts["test"]) == 150


def test_partition_reproductible():
    ids = np.arange(500)
    a = partitionner_apprenants(ids, graine=42)
    b = partitionner_apprenants(ids, graine=42)
    assert all(np.array_equal(a[k], b[k]) for k in a)


def test_detection_fuite_apprenant():
    parts = {"train": np.array([1, 2, 3]), "val": np.array([3, 4]), "test": np.array([5])}
    assert any("partagés" in e for e in verifier_partition(parts, [1, 2, 3, 4, 5]))
