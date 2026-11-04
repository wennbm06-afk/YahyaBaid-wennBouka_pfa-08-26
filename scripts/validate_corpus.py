#!/usr/bin/env python3
"""Contrôle qualité du corpus avant l'ingestion (semaine 2)."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "manifest.jsonl"
REQUIRED = ["doc_id", "title", "family", "doc_type", "access_groups", "path", "sha256", "version", "license"]
GROUPS = {"atelier_auto", "atelier_moto", "chef_atelier"}


def main() -> int:
    if not MANIFEST.exists():
        print("manifest.jsonl absent : lancez collect.py puis build_docs.py"); return 1
    recs = [json.loads(l) for l in MANIFEST.read_text(encoding="utf-8").splitlines() if l.strip()]
    errors, warns = [], []
    hashes = Counter(r.get("sha256") for r in recs)
    for r in recs:
        for k in REQUIRED:
            if not r.get(k):
                errors.append(f"{r.get('doc_id')}: champ manquant '{k}'")
        if not (ROOT / r["path"]).exists():
            errors.append(f"{r['doc_id']}: fichier introuvable {r['path']}")
        if set(r.get("access_groups", [])) - GROUPS:
            errors.append(f"{r['doc_id']}: groupe inconnu {set(r['access_groups']) - GROUPS}")
        if hashes[r.get("sha256")] > 1:
            errors.append(f"{r['doc_id']}: doublon exact (même SHA-256)")
        if r.get("permission") not in ("accordee", "non_requise"):
            warns.append(f"{r['doc_id']}: permission={r.get('permission')} -> exclu de l'index tant que "
                         "l'autorisation écrite n'est pas reçue (LICENCES.md)")
        if (r.get("pages") or 0) > 150:
            warns.append(f"{r['doc_id']}: {r['pages']} pages, penser à n'indexer que les chapitres utiles")

    corpus = [r for r in recs if not r.get("test_only")]
    fam = Counter(r["family"] for r in corpus)
    types = Counter(r["doc_type"] for r in corpus)
    print(f"Documents du corpus : {len(corpus)} (+ {len(recs) - len(corpus)} réservés aux tests)")
    print("Par famille :", dict(fam))
    print("Par type    :", dict(types))
    print("Synthétiques:", sum(r.get("synthetic", False) for r in corpus))
    indexables = [r for r in corpus if r.get("permission") in ("accordee", "non_requise")]
    print(f"Indexables aujourd'hui (permission accordée ou non requise) : {len(indexables)}")
    if not 30 <= len(corpus) <= 50:
        warns.append(f"le sujet demande 30 à 50 documents, vous en avez {len(corpus)}")
    for k in ("voiture", "moto"):
        if fam.get(k, 0) < 5:
            warns.append(f"famille '{k}' sous-représentée ({fam.get(k, 0)} docs)")
    for w in warns:
        print("[ATTENTION]", w)
    for e in errors:
        print("[ERREUR]", e)
    print("\nOK" if not errors else f"\n{len(errors)} erreur(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
