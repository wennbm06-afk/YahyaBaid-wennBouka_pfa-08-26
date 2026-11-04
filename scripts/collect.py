#!/usr/bin/env python3
"""
Collecte des documents PDF listés dans sources.yaml.

- télécharge chaque PDF (reprise : un fichier déjà présent et valide n'est pas re-téléchargé)
- vérifie que le fichier est bien un PDF (signature %PDF) et compte les pages
- calcule un SHA-256 (version du document + détection des doublons)
- écrit les métadonnées dans data/manifest.jsonl (une ligne par document)

Usage :
    python scripts/collect.py                 # tout collecter
    python scripts/collect.py --only jeep_compass_2026_manuel_fr
    python scripts/collect.py --dry-run       # afficher ce qui serait fait
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
MANIFEST = ROOT / "data" / "manifest.jsonl"
HEADERS = {"User-Agent": "MaintiDoc-corpus-collector/1.0 (projet academique)"}
TIMEOUT = 60
RETRIES = 3
PAUSE_S = 2.0  # politesse envers les serveurs


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pdf_page_count(path: Path) -> int | None:
    try:
        import pymupdf  # PyMuPDF >= 1.24
    except ImportError:
        return None
    try:
        with pymupdf.open(path) as d:
            return d.page_count
    except Exception:
        return -1


def is_pdf(path: Path) -> bool:
    with path.open("rb") as f:
        return f.read(5) == b"%PDF-"


def download(url: str, dest: Path) -> None:
    tmp = dest.with_suffix(dest.suffix + ".part")
    last_err = None
    for attempt in range(1, RETRIES + 1):
        try:
            with requests.get(url, headers=HEADERS, timeout=TIMEOUT, stream=True) as r:
                r.raise_for_status()
                with tmp.open("wb") as f:
                    for chunk in r.iter_content(1 << 16):
                        f.write(chunk)
            tmp.replace(dest)
            return
        except Exception as e:  # noqa: BLE001
            last_err = e
            print(f"   tentative {attempt}/{RETRIES} échouée : {e}")
            time.sleep(PAUSE_S * attempt)
    if tmp.exists():
        tmp.unlink()
    raise RuntimeError(f"échec du téléchargement : {last_err}")


def load_manifest() -> dict[str, dict]:
    if not MANIFEST.exists():
        return {}
    out = {}
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            out[rec["doc_id"]] = rec
    return out


def save_manifest(records: dict[str, dict]) -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST.open("w", encoding="utf-8") as f:
        for rec in sorted(records.values(), key=lambda r: r["doc_id"]):
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="doc_id à collecter")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="re-télécharger même si présent")
    args = ap.parse_args()

    cfg = yaml.safe_load((ROOT / "sources.yaml").read_text(encoding="utf-8"))
    docs = cfg["documents"]
    if args.only:
        docs = [d for d in docs if d["doc_id"] in set(args.only)]

    manifest = load_manifest()
    seen_hashes = {r["sha256"]: r["doc_id"] for r in manifest.values() if r.get("sha256")}
    ok = skipped = failed = 0

    for d in docs:
        doc_id, url = d["doc_id"], (d.get("url") or "").strip()
        dest = RAW_DIR / d["family"] / f"{doc_id}.pdf"
        dest.parent.mkdir(parents=True, exist_ok=True)
        manual = d.get("download") == "manual"

        if manual and not dest.exists():
            print(f"[MAIN] {doc_id} : téléchargement manuel requis\n"
                  f"       1. ouvrir {d.get('landing_url')}\n"
                  f"       2. accepter les conditions, cliquer sur le lien PDF\n"
                  f"       3. enregistrer le fichier sous {dest.relative_to(ROOT)}\n"
                  f"       4. relancer collect.py")
            skipped += 1
            continue
        if not manual and not url:
            print(f"[--] {doc_id} : pas d'URL (à compléter dans sources.yaml)")
            skipped += 1
            continue
        if not d.get("verified", False):
            print(f"[!!] {doc_id} : verified=false, vérifiez l'URL avant collecte -> ignoré")
            skipped += 1
            continue

        print(f"[..] {doc_id}")
        if args.dry_run:
            print(f"     -> {url or d.get('landing_url')}\n     -> {dest.relative_to(ROOT)}")
            continue

        try:
            if not manual and (args.force or not dest.exists() or not is_pdf(dest)):
                download(url, dest)
                time.sleep(PAUSE_S)
            if not is_pdf(dest):
                if manual:
                    raise RuntimeError(f"{dest.relative_to(ROOT)} n'est pas un PDF valide : retéléchargez-le")
                dest.unlink()
                raise RuntimeError("le fichier reçu n'est pas un PDF (page HTML, captcha ?) : "
                                   "ouvrez l'URL dans un navigateur et déposez le PDF à la main "
                                   f"dans {dest.parent.relative_to(ROOT)}/{doc_id}.pdf")
            digest = sha256_of(dest)
            if digest in seen_hashes and seen_hashes[digest] != doc_id:
                print(f"     doublon exact de {seen_hashes[digest]} -> à retirer de sources.yaml")
            seen_hashes[digest] = doc_id
            rec = {
                "doc_id": doc_id,
                "title": d["title"],
                "family": d["family"],
                "model": d.get("model"),
                "doc_type": d["doc_type"],
                "lang": d.get("lang", "fr"),
                "source_url": url or d.get("landing_url"),
                "publisher": d.get("publisher"),
                "license": d.get("license"),
                "permission": d.get("permission", "a_demander"),
                "access_groups": d["access_groups"],
                "path": str(dest.relative_to(ROOT)),
                "sha256": digest,
                "version": digest[:12],  # version = empreinte du contenu
                "size_bytes": dest.stat().st_size,
                "pages": pdf_page_count(dest),
                "collected_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "synthetic": False,
            }
            manifest[doc_id] = rec
            save_manifest(manifest)  # sauvegarde à chaque doc (reprise possible)
            print(f"[OK] {doc_id} : {rec['pages']} pages, {rec['size_bytes']/1e6:.1f} Mo")
            ok += 1
        except Exception as e:  # noqa: BLE001
            print(f"[KO] {doc_id} : {e}")
            failed += 1

    print(f"\nTerminé : {ok} OK, {skipped} ignorés, {failed} échecs -> {MANIFEST.relative_to(ROOT)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
