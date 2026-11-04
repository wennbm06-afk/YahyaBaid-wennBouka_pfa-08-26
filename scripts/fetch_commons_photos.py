#!/usr/bin/env python3
"""
Collecte des PHOTOS réelles de tableaux de bord sous licence libre (Wikimedia Commons)
pour les scénarios « question avec image » (section 10 du sujet).

- recherche par l'API officielle (espace de noms Fichier), requêtes ciblées voiture / moto
- ne garde que CC0, domaine public, CC BY et CC BY-SA ; auteur + licence conservés
- photos stockées dans data/images/photos_terrain/commons/ (taille réduite à 1280 px)
- ajoute une ligne par photo à labels.csv, avec les champs à annoter laissés vides

Ces photos complètent celles que l'équipe prend elle-même : elles ne montrent pas
forcément les modèles exacts du corpus. À chaque photo, vérifier à l'oeil qu'aucune
plaque ni aucun visage n'est lisible avant de l'utiliser.

Usage :
    python scripts/fetch_commons_photos.py --per-query 8
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import re
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "MaintiDoc-corpus/1.0 (projet academique; script de collecte)"}
OUT = ROOT / "data" / "images" / "photos_terrain" / "commons"
LABELS = ROOT / "data" / "images" / "photos_terrain" / "labels.csv"
ALLOWED = re.compile(r"^(CC0|Public domain|PD|CC BY(-SA)? [0-9.]+)", re.I)

# (famille, requête). Les requêtes nommant les modèles du corpus passent en premier.
QUERIES = [
    ("voiture", "Jeep Compass instrument cluster"),
    ("voiture", "Jeep Renegade dashboard"),
    ("voiture", "Jeep Wrangler dashboard"),
    ("voiture", "Jeep Wrangler interior"),
    ("voiture", "check engine light dashboard"),
    ("voiture", "car instrument cluster warning lights"),
    ("voiture", "oil pressure warning light car"),
    ("moto", "Honda PCX instrument"),
    ("moto", "Honda SH300i"),
    ("moto", "Honda SH150i"),
    ("moto", "Honda Grom speedometer"),
    ("moto", "Honda SH scooter speedometer"),
    ("moto", "motorcycle instrument cluster"),
    ("moto", "scooter speedometer dashboard"),
    ("moto", "motorcycle dashboard warning lights"),
]


def api(params: dict) -> dict:
    r = requests.get(API, params={"format": "json", "formatversion": 2, **params},
                     headers=HEADERS, timeout=60)
    r.raise_for_status()
    return r.json()


def clean(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def search(query: str, n: int) -> list[dict]:
    d = api({"action": "query", "generator": "search", "gsrsearch": f"{query} filetype:bitmap",
             "gsrnamespace": 6, "gsrlimit": n, "prop": "imageinfo",
             "iiprop": "url|extmetadata|mime", "iiurlwidth": 1280})
    out = []
    for p in d.get("query", {}).get("pages", []):
        ii = (p.get("imageinfo") or [{}])[0]
        if not str(ii.get("mime", "")).startswith("image/"):
            continue
        meta = ii.get("extmetadata", {})
        out.append({
            "title": p["title"],
            "url": ii.get("thumburl") or ii.get("url"),
            "page_url": ii.get("descriptionurl"),
            "license": clean(meta.get("LicenseShortName", {}).get("value", "")),
            "artist": clean(meta.get("Artist", {}).get("value", "")) or "inconnu",
            "description": clean(meta.get("ImageDescription", {}).get("value", ""))[:300],
        })
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-query", type=int, default=8)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    attrib_path = OUT / "attribution.json"
    attrib = json.loads(attrib_path.read_text(encoding="utf-8")) if attrib_path.exists() else {}
    existing = set()
    if LABELS.exists():
        with LABELS.open(encoding="utf-8") as f:
            existing = {row["image_file"] for row in csv.DictReader(f)}

    new_rows = []
    for family, q in QUERIES:
        try:
            results = search(q, args.per_query)
        except Exception as e:  # noqa: BLE001
            print(f"[KO] requête « {q} » : {e}")
            continue
        for f in results:
            if not ALLOWED.match(f["license"]):
                continue
            stem = re.sub(r"[^A-Za-z0-9._-]", "_", f["title"].removeprefix("File:"))[:90]
            name = Path(stem).stem + Path(stem).suffix.lower().replace(".jpeg", ".jpg")
            rel = f"commons/{name}"
            if rel in existing or name in attrib:
                continue
            r = requests.get(f["url"], headers=HEADERS, timeout=60)
            r.raise_for_status()
            (OUT / name).write_bytes(r.content)
            attrib[name] = {**f, "family_guess": family, "query": q}
            existing.add(rel)
            new_rows.append({"image_file": rel, "family": family, "model": "", "equipment_id": "",
                             "lights_visible": "", "light_state": "", "readable": "",
                             "question": "", "expected_status": "", "expected_doc_ids": "",
                             "notes": f"Commons {f['license']} - {f['artist']} - {f['page_url']}"})
            print(f"[OK] {name} ({f['license']})")
            time.sleep(0.5)
        time.sleep(1)

    attrib_path.write_text(json.dumps(attrib, ensure_ascii=False, indent=1), encoding="utf-8")
    if new_rows:
        with LABELS.open("a", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(new_rows[0].keys()))
            w.writerows(new_rows)
    print(f"\n{len(new_rows)} nouvelles photos -> {OUT.relative_to(ROOT)} ; "
          f"à annoter dans {LABELS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
