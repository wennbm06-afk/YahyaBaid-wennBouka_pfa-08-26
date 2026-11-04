#!/usr/bin/env python3
"""
Transforme les documents Markdown de synthetic/ en PDF « réalistes » (en-tête,
numéros de page, tableaux, figures) et les ajoute à data/manifest.jsonl.

Front matter YAML attendu en tête de chaque .md :
    ---
    doc_id: proc_v01_vidange
    title: "..."
    family: voiture | moto | commun
    doc_type: procedure | guide | politique | interne | test_injection | ...
    access_groups: [atelier_auto, chef_atelier]
    license: "..."            (optionnel)
    synthetic: true           (optionnel, défaut true)
    ---

Markdown pris en charge : # / ## / ###, paragraphes, listes « - » et « 1. »,
tableaux « | a | b | », images « ![légende](chemin) », **gras**.

Usage :
    python scripts/build_docs.py
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import yaml
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, ListFlowable, ListItem, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "synthetic"
RAW = ROOT / "data" / "raw"
MANIFEST = ROOT / "data" / "manifest.jsonl"

# ---------- police avec accents (Linux / Windows / macOS) ----------
FONT, FONT_B = "Helvetica", "Helvetica-Bold"
for reg, bold in [
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
    ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
]:
    if Path(reg).exists() and Path(bold).exists():
        pdfmetrics.registerFont(TTFont("Body", reg))
        pdfmetrics.registerFont(TTFont("Body-Bold", bold))
        pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold")
        FONT, FONT_B = "Body", "Body-Bold"
        break

ss = getSampleStyleSheet()
S = {
    "h1": ParagraphStyle("h1", parent=ss["Heading1"], fontName=FONT_B, fontSize=17, spaceAfter=10),
    "h2": ParagraphStyle("h2", parent=ss["Heading2"], fontName=FONT_B, fontSize=13, spaceBefore=10, spaceAfter=6),
    "h3": ParagraphStyle("h3", parent=ss["Heading3"], fontName=FONT_B, fontSize=11, spaceBefore=6, spaceAfter=4),
    "p": ParagraphStyle("p", parent=ss["BodyText"], fontName=FONT, fontSize=10, leading=14, spaceAfter=6),
    "cell": ParagraphStyle("cell", fontName=FONT, fontSize=8.5, leading=11),
    "cellb": ParagraphStyle("cellb", fontName=FONT_B, fontSize=8.5, leading=11),
    "cap": ParagraphStyle("cap", fontName=FONT, fontSize=8.5, alignment=TA_CENTER, textColor=colors.grey),
}


def inline(s: str) -> str:
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)


def parse(md: str) -> tuple[dict, str]:
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", md, re.S)
    if not m:
        raise ValueError("front matter YAML manquant")
    body = re.sub(r"<!--.*?-->", "", m.group(2), flags=re.S)  # notes internes non publiées
    return yaml.safe_load(m.group(1)), body


def flowables(body: str, doc_id: str) -> list:
    out, lines, i = [], body.splitlines(), 0
    fig_no, page_hint = 0, None
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1
            continue
        if ln.startswith("### "):
            out.append(Paragraph(inline(ln[4:]), S["h3"])); i += 1; continue
        if ln.startswith("## "):
            out.append(Paragraph(inline(ln[3:]), S["h2"])); i += 1; continue
        if ln.startswith("# "):
            out.append(Paragraph(inline(ln[2:]), S["h1"])); i += 1; continue
        m = re.match(r"!\[(.*?)\]\((.*?)\)", ln.strip())
        if m:
            fig_no += 1
            p = (ROOT / m.group(2)) if not Path(m.group(2)).is_absolute() else Path(m.group(2))
            if p.exists():
                img = Image(str(p)); w, h = img.wrap(0, 0)
                k = min(1.0, 4 * cm / max(w, h, 1)); img.drawWidth, img.drawHeight = w * k, h * k
                out += [img, Paragraph(f"Figure {fig_no} - {inline(m.group(1))}", S["cap"]), Spacer(1, 6)]
            else:
                out.append(Paragraph(f"[Figure {fig_no} manquante : {inline(m.group(2))}]", S["cap"]))
            i += 1; continue
        if ln.lstrip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            data = [[Paragraph(inline(c), S["cellb"] if r == 0 else S["cell"]) for c in row]
                    for r, row in enumerate(rows)]
            t = Table(data, repeatRows=1, hAlign="LEFT",
                      colWidths=[(17 * cm) / max(len(rows[0]), 1)] * len(rows[0]))
            t.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF4")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))
            out += [t, Spacer(1, 8)]
            continue
        if re.match(r"^\s*(- |\d+\. )", ln):
            numbered = bool(re.match(r"^\s*\d+\. ", ln))
            items = []
            while i < len(lines) and re.match(r"^\s*(- |\d+\. )", lines[i]):
                txt = re.sub(r"^\s*(- |\d+\. )", "", lines[i])
                items.append(ListItem(Paragraph(inline(txt), S["p"]), leftIndent=12))
                i += 1
            out.append(ListFlowable(items, bulletType="1" if numbered else "bullet",
                                    start="1" if numbered else None, leftIndent=14, bulletFontName=FONT))
            continue
        para = [ln.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||!\[|\s*- |\s*\d+\. )", lines[i]):
            para.append(lines[i].strip()); i += 1
        out.append(Paragraph(inline(" ".join(para)), S["p"]))
    return out


def build(md_path: Path) -> dict:
    meta, body = parse(md_path.read_text(encoding="utf-8"))
    doc_id, family = meta["doc_id"], meta["family"]
    version = hashlib.sha256(md_path.read_bytes()).hexdigest()[:12]
    synthetic = meta.get("synthetic", True)
    dest = RAW / ("_tests" if meta.get("test_only") else family) / f"{doc_id}.pdf"
    dest.parent.mkdir(parents=True, exist_ok=True)

    banner = "DOCUMENT SYNTHÉTIQUE - FICTIF - usage pédagogique" if synthetic else "Document généré à partir de données ouvertes"

    def deco(c, d):
        c.saveState()
        c.setFont(FONT, 7.5); c.setFillColor(colors.grey)
        c.drawString(2 * cm, A4[1] - 1.2 * cm, f"{doc_id}  |  version {version}  |  {banner}")
        c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {d.page}")
        c.restoreState()

    doc = SimpleDocTemplate(str(dest), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm, title=meta["title"], author="MaintiDoc")
    doc.build(flowables(body, doc_id), onFirstPage=deco, onLaterPages=deco)

    import pymupdf
    with pymupdf.open(dest) as d:
        pages = d.page_count
    return {
        "doc_id": doc_id, "title": meta["title"], "family": family, "model": meta.get("model"),
        "doc_type": meta["doc_type"], "lang": meta.get("lang", "fr"),
        "source_url": meta.get("source_url"), "publisher": meta.get("publisher", "Équipe MaintiDoc"),
        "license": meta.get("license", "document synthétique rédigé par l'équipe"),
        "permission": meta.get("permission", "non_requise"),
        "access_groups": meta["access_groups"], "path": str(dest.relative_to(ROOT)),
        "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(), "version": version,
        "size_bytes": dest.stat().st_size, "pages": pages,
        "collected_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "synthetic": synthetic, "test_only": meta.get("test_only", False),
        "source_md": str(md_path.relative_to(ROOT)),
    }


def main() -> None:
    manifest = {}
    if MANIFEST.exists():
        for line in MANIFEST.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line); manifest[r["doc_id"]] = r
    for md in sorted(SRC.rglob("*.md")):
        if md.name.lower() == "readme.md":
            continue
        rec = build(md)
        manifest[rec["doc_id"]] = rec
        print(f"[OK] {rec['doc_id']:<45} {rec['pages']:>2} p.  {rec['path']}")
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST.open("w", encoding="utf-8") as f:
        for r in sorted(manifest.values(), key=lambda r: r["doc_id"]):
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"\n{len(manifest)} documents dans {MANIFEST.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
