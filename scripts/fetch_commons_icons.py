#!/usr/bin/env python3
"""
Télécharge des pictogrammes de voyants depuis Wikimedia Commons (licences libres
uniquement) et génère une planche synthetic/atlas/ATLAS-01_pictogrammes.md
qui deviendra un PDF illustré (éléments visuels pour la recherche CLIP).

- API officielle MediaWiki (pas de scraping HTML)
- licence vérifiée fichier par fichier ; auteur et licence conservés
- les SVG sont récupérés sous forme de vignette PNG rendue par Commons

Usage :
    python scripts/fetch_commons_icons.py --limit 80
    python scripts/fetch_commons_icons.py --category "Category:Dashboard SVG icons" --limit 150
"""
from __future__ import annotations

import argparse
import html
import json
import re
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "MaintiDoc-corpus/1.0 (projet academique; script de collecte)"}
OUT_IMG = ROOT / "data" / "images" / "commons_icons"
OUT_MD = ROOT / "synthetic" / "atlas"
ALLOWED = re.compile(r"^(CC0|Public domain|PD|CC BY(-SA)? [0-9.]+)", re.I)


def api(params: dict) -> dict:
    params = {"format": "json", "formatversion": 2, **params}
    r = requests.get(API, params=params, headers=HEADERS, timeout=60)
    r.raise_for_status()
    return r.json()


def list_files(category: str, limit: int) -> list[str]:
    titles, cont = [], {}
    while len(titles) < limit:
        d = api({"action": "query", "list": "categorymembers", "cmtitle": category,
                 "cmtype": "file", "cmlimit": 500, **cont})
        titles += [m["title"] for m in d["query"]["categorymembers"]]
        if "continue" not in d:
            break
        cont = d["continue"]
    return titles[:limit]


def strip_html(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def info(titles: list[str]) -> list[dict]:
    out = []
    for i in range(0, len(titles), 40):
        d = api({"action": "query", "titles": "|".join(titles[i:i + 40]), "prop": "imageinfo",
                 "iiprop": "url|extmetadata", "iiurlwidth": 256})
        for p in d["query"]["pages"]:
            ii = (p.get("imageinfo") or [{}])[0]
            meta = ii.get("extmetadata", {})
            out.append({
                "title": p["title"],
                "thumb_url": ii.get("thumburl") or ii.get("url"),
                "page_url": ii.get("descriptionurl"),
                "license": strip_html(meta.get("LicenseShortName", {}).get("value", "")),
                "artist": strip_html(meta.get("Artist", {}).get("value", "")) or "inconnu",
                "description": strip_html(meta.get("ImageDescription", {}).get("value", ""))[:200],
            })
        time.sleep(1)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--category", default="Category:Dashboard SVG icons")
    ap.add_argument("--limit", type=int, default=80)
    args = ap.parse_args()

    OUT_IMG.mkdir(parents=True, exist_ok=True)
    OUT_MD.mkdir(parents=True, exist_ok=True)
    files = info(list_files(args.category, args.limit))
    kept = []
    for f in files:
        if not ALLOWED.match(f["license"]):
            print(f"[--] licence non retenue ({f['license'] or '?'}) : {f['title']}")
            continue
        name = re.sub(r"[^A-Za-z0-9._-]", "_", f["title"].removeprefix("File:"))
        dest = OUT_IMG / (Path(name).stem + ".png")
        if not dest.exists():
            r = requests.get(f["thumb_url"], headers=HEADERS, timeout=60)
            r.raise_for_status()
            dest.write_bytes(r.content)
            time.sleep(0.5)
        f["local_path"] = str(dest.relative_to(ROOT))
        kept.append(f)
        print(f"[OK] {f['title']} ({f['license']})")

    (OUT_IMG / "attribution.json").write_text(json.dumps(kept, ensure_ascii=False, indent=1), encoding="utf-8")

    lines = [
        "---",
        "doc_id: atlas-01_pictogrammes_commons",
        'title: "Planche de pictogrammes de voyants (Wikimedia Commons)"',
        "family: commun",
        "doc_type: planche_pictogrammes",
        "synthetic: false",
        "access_groups: [atelier_auto, atelier_moto, chef_atelier]",
        'license: "par image, voir légende (licences libres Wikimedia Commons)"',
        f"source_url: https://commons.wikimedia.org/wiki/{args.category.replace(' ', '_')}",
        "---", "",
        "# Planche de pictogrammes de voyants",
        "",
        "Pictogrammes génériques issus de Wikimedia Commons. Le nom de chaque fichier décrit le "
        "voyant ; la signification exacte et la conduite à tenir dépendent du véhicule : "
        "toujours vérifier dans la notice du constructeur.",
        "",
    ]
    for f in kept:
        label = Path(f["title"].removeprefix("File:")).stem.replace("_", " ")
        lines += [f"## {label}", "",
                  f"![{label}]({f['local_path']})", "",
                  f"Source : {f['page_url']} - Auteur : {f['artist']} - Licence : {f['license']}", ""]
    (OUT_MD / "ATLAS-01_pictogrammes_commons.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"\n{len(kept)}/{len(files)} images retenues -> {OUT_IMG.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
