"""Chargement, audit, nettoyage et partition du corpus ASSISTments 2009-2010.

Toutes les fonctions sont pures (DataFrame -> DataFrame / dict) pour être testables
sur de petits jeux construits à la main.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

COLONNES_UTILES = ["order_id", "user_id", "problem_id", "skill_id", "skill_name", "correct", "original", "attempt_count", "hint_count"]


def sha256(chemin: str | Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def charger_brut(chemin: str | Path, encodage: str = "latin-1") -> pd.DataFrame:
    return pd.read_csv(chemin, encoding=encodage, low_memory=False)


def _stats_longueurs(longueurs: pd.Series) -> dict:
    q = longueurs.quantile([0.25, 0.5, 0.75, 0.9, 0.99])
    return {
        "nb": int(longueurs.size), "min": int(longueurs.min()), "q25": float(q[0.25]), "mediane": float(q[0.5]),
        "q75": float(q[0.75]), "q90": float(q[0.9]), "q99": float(q[0.99]), "max": int(longueurs.max()),
        "moyenne": round(float(longueurs.mean()), 2),
    }


def auditer(df: pd.DataFrame) -> dict:
    """Statistiques descriptives et anomalies d'un DataFrame de traces."""
    manquants = df.isna().sum()
    seq_user = df.groupby("user_id").size()
    seq_user_skill = df.dropna(subset=["skill_id"]).groupby(["user_id", "skill_id"]).size()
    nb_skills_par_ordre = df.dropna(subset=["skill_id"]).groupby("order_id")["skill_id"].nunique()
    noms_par_skill = df.dropna(subset=["skill_id", "skill_name"]).groupby("skill_id")["skill_name"].nunique()
    trie = df.groupby("user_id")["order_id"].apply(lambda s: s.is_monotonic_increasing)
    return {
        "nb_lignes": int(len(df)),
        "nb_apprenants": int(df["user_id"].nunique()),
        "nb_competences_id": int(df["skill_id"].nunique()),
        "nb_competences_nom": int(df["skill_name"].nunique()),
        "nb_problemes": int(df["problem_id"].nunique()),
        "taux_reussite": round(float(df["correct"].mean()), 4),
        "valeurs_correct": sorted(map(int, df["correct"].unique())),
        "lignes_original_1": int((df["original"] == 1).sum()),
        "lignes_etayage_original_0": int((df["original"] == 0).sum()),
        "manquants": {k: int(v) for k, v in manquants[manquants > 0].items()},
        "doublons_lignes_completes": int(df.duplicated().sum()),
        "doublons_order_id": int(df["order_id"].duplicated().sum()),
        "doublons_order_id_skill_id": int(df.duplicated(["order_id", "skill_id"]).sum()),
        "ordres_multi_competences": int((nb_skills_par_ordre > 1).sum()),
        "skill_id_avec_plusieurs_noms": int((noms_par_skill > 1).sum()),
        "part_apprenants_ordre_deja_trie": round(float(trie.mean()), 4),
        "longueur_sequence_par_apprenant": _stats_longueurs(seq_user),
        "longueur_sequence_apprenant_competence": _stats_longueurs(seq_user_skill),
    }


def nettoyer(df: pd.DataFrame, supprimer_skill_manquant=True, garder_original_seulement=True,
             dedoublonner_sur=("order_id", "skill_id"), tri=("user_id", "order_id")) -> tuple[pd.DataFrame, list[dict]]:
    """Applique les règles de nettoyage et journalise l'effet de chaque étape."""
    journal = []

    def etape(nom, d):
        journal.append({"etape": nom, "lignes": int(len(d)), "apprenants": int(d["user_id"].nunique())})

    d = df.copy()
    etape("brut", d)
    if supprimer_skill_manquant:
        d = d.dropna(subset=["skill_id"])
        etape("suppression skill_id manquant", d)
    if garder_original_seulement:
        d = d[d["original"] == 1]
        etape("conservation original == 1", d)
    if dedoublonner_sur:
        d = d.drop_duplicates(subset=list(dedoublonner_sur), keep="first")
        etape("dédoublonnage (order_id, skill_id)", d)
    d = d.sort_values(list(tri), kind="mergesort").reset_index(drop=True)
    d["skill_id"] = d["skill_id"].astype(int)
    d["correct"] = d["correct"].astype(int)
    etape("tri chronologique", d)
    return d[[c for c in COLONNES_UTILES if c in d.columns]], journal


def partitionner_apprenants(user_ids, proportions=(0.70, 0.15, 0.15), graine=42) -> dict[str, np.ndarray]:
    """Partition disjointe des identifiants d'apprenants."""
    ids = np.array(sorted(pd.unique(np.asarray(user_ids))))
    rng = np.random.default_rng(graine)
    rng.shuffle(ids)
    n = len(ids)
    n_train = int(round(proportions[0] * n))
    n_val = int(round(proportions[1] * n))
    return {
        "train": np.sort(ids[:n_train]),
        "val": np.sort(ids[n_train:n_train + n_val]),
        "test": np.sort(ids[n_train + n_val:]),
    }


def verifier_partition(parts: dict[str, np.ndarray], tous_ids) -> list[str]:
    erreurs = []
    noms = list(parts)
    for i, a in enumerate(noms):
        for b in noms[i + 1:]:
            inter = np.intersect1d(parts[a], parts[b])
            if inter.size:
                erreurs.append(f"{inter.size} apprenants partagés entre {a} et {b}")
    union = np.unique(np.concatenate(list(parts.values())))
    if not np.array_equal(union, np.unique(np.asarray(tous_ids))):
        erreurs.append("l'union des partitions ne couvre pas exactement l'ensemble des apprenants")
    return erreurs


def ajouter_opportunite(df: pd.DataFrame) -> pd.DataFrame:
    """Rang (1, 2, ...) de chaque interaction dans la séquence (apprenant, compétence)."""
    d = df.copy()
    d["opportunite"] = d.groupby(["user_id", "skill_id"]).cumcount() + 1
    return d
