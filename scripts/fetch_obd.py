#!/usr/bin/env python3
"""
Récupère la base OBDex (codes défaut OBD-II génériques, données CC0) et produit :
  - data/obd/generic_full.json      copie brute (pour le futur outil MCP lookup_dtc)
  - data/obd/dtc_subset.json        sous-ensemble utile à l'atelier
  - synthetic/obd/OBD-*.md          fiches par système, rendues en PDF par build_docs.py

Usage :
    python scripts/fetch_obd.py
    python scripts/fetch_obd.py --input generic.json   # fichier déjà téléchargé
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
URL = "https://foerbsnavi.github.io/OBDex/generic.json"
OUT_DATA = ROOT / "data" / "obd"
OUT_MD = ROOT / "synthetic" / "obd"

# Systèmes retenus : (doc_id, titre FR, groupes d'accès, liste de plages de codes)
SYSTEMS = [
    ("OBD-01_allumage_rates", "Codes défaut - Ratés d'allumage et capteurs moteur",
     ["P0300-P0306", "P0325-P0328", "P0335-P0339", "P0340-P0344"]),
    ("OBD-02_melange_air_carburant", "Codes défaut - Mélange air/carburant, débitmètre, sondes lambda",
     ["P0100-P0104", "P0130-P0141", "P0171-P0175"]),
    ("OBD-03_refroidissement_papillon", "Codes défaut - Température moteur et papillon des gaz",
     ["P0115-P0119", "P0125-P0128", "P0120-P0123", "P0505-P0507"]),
    ("OBD-04_antipollution", "Codes défaut - Catalyseur et circuit EVAP",
     ["P0420-P0421", "P0430-P0431", "P0440-P0456"]),
    ("OBD-05_electrique_reseau", "Codes défaut - Tension, vitesse véhicule et réseau CAN",
     ["P0500-P0503", "P0560-P0563", "U0100-U0101", "U0121-U0122"]),
]
ACCESS = ["atelier_auto", "atelier_moto", "chef_atelier"]


def expand(rng: str) -> set[str]:
    a, b = rng.split("-")
    prefix, start, end = a[0], int(a[1:]), int(b[1:])
    return {f"{prefix}{n:04d}" for n in range(start, end + 1)}


def txt(v, lang="en") -> str:
    if isinstance(v, dict):
        return str(v.get(lang) or v.get("en") or next(iter(v.values()), ""))
    return "" if v is None else str(v)


def load(input_path: str | None) -> list[dict]:
    if input_path:
        data = json.loads(Path(input_path).read_text(encoding="utf-8"))
    else:
        r = requests.get(URL, timeout=60, headers={"User-Agent": "MaintiDoc-corpus/1.0"})
        r.raise_for_status()
        data = r.json()
    if isinstance(data, dict):  # tolérer {"codes": [...]}
        data = data.get("codes") or data.get("dtcs") or list(data.values())[0]
    return data


def fiche(code: dict) -> str:
    lines = [f"## {code['code']} - {txt(code.get('title'))}", ""]
    desc = txt(code.get("description"))
    if desc:
        lines += [f"Description (EN) : {desc.strip()}", ""]
    flags = code.get("flags") or {}
    if flags:
        mil = "oui" if flags.get("mil") else "non"
        limp = "possible" if flags.get("limp_mode_possible") else "non indiqué"
        lines += [f"Allume le voyant moteur (MIL) : {mil}. Mode dégradé : {limp}.", ""]
    causes = code.get("common_causes") or []
    if causes:
        lines.append("Causes fréquentes (EN) :")
        for c in causes:
            lines.append(f"- [{c.get('likelihood', '?')}] {txt(c.get('label'))}")
        lines.append("")
    symptoms = code.get("symptoms") or []
    if symptoms:
        lines.append("Symptômes (EN) :")
        lines += [f"- {txt(s)}" for s in symptoms]
        lines.append("")
    rep = code.get("repair") or {}
    if rep:
        lines += [f"Difficulté : {rep.get('difficulty', '?')} ; "
                  f"temps estimé (h) : {rep.get('estimated_hours', '?')}.", ""]
    rel = code.get("related_codes") or []
    if rel:
        lines += [f"Codes liés : {', '.join(rel)}", ""]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input")
    args = ap.parse_args()

    codes = load(args.input)
    OUT_DATA.mkdir(parents=True, exist_ok=True)
    OUT_MD.mkdir(parents=True, exist_ok=True)
    (OUT_DATA / "generic_full.json").write_text(json.dumps(codes, ensure_ascii=False), encoding="utf-8")
    by_code = {c["code"]: c for c in codes if "code" in c}

    subset = {}
    for doc_id, title, ranges in SYSTEMS:
        wanted = sorted(set().union(*(expand(r) for r in ranges)))
        found = [by_code[c] for c in wanted if c in by_code]
        subset.update({c["code"]: c for c in found})
        body = "\n".join(fiche(c) for c in found)
        front = (
            "---\n"
            f"doc_id: {doc_id.lower()}\n"
            f"title: \"{title}\"\n"
            "family: commun\n"
            "doc_type: fiche_codes_defaut\n"
            "synthetic: false\n"
            f"access_groups: [{', '.join(ACCESS)}]\n"
            "license: \"CC0-1.0 (données OBDex, foerbsnavi/OBDex)\"\n"
            "source_url: https://github.com/foerbsnavi/OBDex\n"
            "---\n\n"
        )
        intro = (
            f"# {title}\n\n"
            "Fiches générées à partir de la base ouverte OBDex (codes génériques SAE J2012). "
            "Un code défaut décrit un symptôme détecté par le calculateur, pas une panne certaine : "
            "le diagnostic doit être confirmé par des mesures. Les codes constructeur (P1xxx) "
            "ne sont pas couverts.\n\n"
        )
        (OUT_MD / f"{re.sub(r'[^A-Za-z0-9_-]', '_', doc_id)}.md").write_text(front + intro + body, encoding="utf-8")
        print(f"{doc_id}: {len(found)}/{len(wanted)} codes trouvés")

    (OUT_DATA / "dtc_subset.json").write_text(json.dumps(subset, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Total : {len(codes)} codes dans la base, {len(subset)} retenus -> {OUT_DATA}")


if __name__ == "__main__":
    main()
