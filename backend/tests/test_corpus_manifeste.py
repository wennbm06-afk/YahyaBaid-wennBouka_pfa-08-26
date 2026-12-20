"""Tests du corpus du RAG (étape RAG-1, 20/12/2026) : le manifeste décrit exactement les fichiers versionnés.

Ce que ces tests garantissent : chaque document cité par le RAG est l'octet près celui qui a été inventorié
(taille et SHA-256), aucun fichier de textes/ n'échappe au manifeste, la provenance et la licence sont écrites,
et l'approbation de l'encadrant n'est pas présumée. Ils ne disent rien de la qualité des réponses du RAG.
"""
import hashlib

import pytest
import yaml

from pfa08.chemins import RACINE_BACKEND

CORPUS = RACINE_BACKEND / "corpus"
MANIFESTES = sorted(CORPUS.glob("*/manifeste.yaml"))


def _lire(chemin):
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))


def test_au_moins_un_corpus():
    assert MANIFESTES, "aucun manifeste dans backend/corpus/"


@pytest.mark.parametrize("manifeste", MANIFESTES, ids=lambda p: p.parent.name)
def test_chaque_fichier_inventorie_est_intact(manifeste):
    m = _lire(manifeste)
    for entree in m["textes"] + m["licence_fichiers"]:
        fichier = manifeste.parent / entree["fichier"]
        octets = fichier.read_bytes()
        assert len(octets) == entree["octets"], entree["fichier"]
        assert hashlib.sha256(octets).hexdigest() == entree["sha256"], entree["fichier"]


@pytest.mark.parametrize("manifeste", MANIFESTES, ids=lambda p: p.parent.name)
def test_aucun_fichier_hors_manifeste(manifeste):
    m = _lire(manifeste)
    declares = {e["fichier"] for e in m["textes"] + m["licence_fichiers"]}
    presents = {p.relative_to(manifeste.parent).as_posix()
                for p in manifeste.parent.rglob("*") if p.is_file() and p.name != "manifeste.yaml"}
    assert presents == declares


@pytest.mark.parametrize("manifeste", MANIFESTES, ids=lambda p: p.parent.name)
def test_provenance_licence_et_approbation_ecrites(manifeste):
    m = _lire(manifeste)
    assert m["document"] == manifeste.parent.name
    assert m["version"] and m["langue"]
    assert m["source"]["archive"].startswith("https://")
    assert len(m["source"]["archive_sha256"]) == 64
    assert m["licence"]["documentation"] and m["licence"]["redistribution"]
    # L'approbation de l'encadrant n'est jamais présumée : le champ existe et dit son état.
    assert "encadrant" in m["approbation"]
