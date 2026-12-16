"""Contrôle de niveau 2 : régénération comparée aux artefacts archivés, avec des tolérances fixées À L'AVANCE.

Rôle : comparer un dossier de référence (archive extraite) et un dossier régénéré (la même archive après rejeu)
fichier par fichier, selon les règles de configs/rejeu.yaml (section regeneration), écrites le 16/12/2026 avant
toute régénération. Une règle associe un motif de chemin à un mode :
  * identique : mêmes octets ;
  * numerique : JSON ou CSV de même structure ; textes égaux ; nombres à `tolerance_abs` près ; les clés de
    `cles_ignorees` (dates, durées d'exécution) ne sont pas comparées ;
  * exclu : fichier volontairement non comparé (journaux d'exécution, horodatés), avec le motif dans la config.
Seuls les fichiers sous les préfixes de `perimetre` (reports/, data/) sont examinés. Un fichier régénéré absent
est un écart. Le premier motif qui correspond s'applique ; un fichier du périmètre sans règle n'est pas comparé,
mais il est listé, pour qu'aucun oubli ne passe inaperçu.
"""
from __future__ import annotations

import csv
import fnmatch
import json
import math
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Ecart:
    fichier: str
    detail: str


def _nombre(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def comparer_valeurs(a, b, tolerance: float, ignorees: set[str], chemin: str = "") -> list[str]:
    """Écarts entre deux structures JSON (dictionnaires, listes, nombres, textes)."""
    if isinstance(a, dict) and isinstance(b, dict):
        ecarts = [f"{chemin}/{k} : clé présente d'un seul côté" for k in sorted(set(a) ^ set(b)) if k not in ignorees]
        for k in sorted(set(a) & set(b)):
            if k not in ignorees:
                ecarts += comparer_valeurs(a[k], b[k], tolerance, ignorees, f"{chemin}/{k}")
        return ecarts
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{chemin} : {len(a)} éléments contre {len(b)}"]
        return [e for i, (x, y) in enumerate(zip(a, b)) for e in comparer_valeurs(x, y, tolerance, ignorees, f"{chemin}[{i}]")]
    if _nombre(a) and _nombre(b):
        if math.isnan(a) and math.isnan(b):
            return []
        return [] if abs(a - b) <= tolerance else [f"{chemin} : {a} contre {b} (écart {abs(a - b):.3g} > {tolerance})"]
    return [] if a == b else [f"{chemin} : {a!r} contre {b!r}"]


def _lire_csv(chemin: Path) -> list[list]:
    """Lignes d'un CSV, chaque cellule convertie en nombre quand c'est possible."""
    def valeur(x: str):
        try:
            return float(x)
        except ValueError:
            return x
    with open(chemin, encoding="utf-8", newline="") as f:
        return [[valeur(x) for x in ligne] for ligne in csv.reader(f)]


def comparer_fichier(ref: Path, regen: Path, regle: dict, ignorees: set[str]) -> list[str]:
    """Écarts entre deux fichiers selon la règle (mode identique ou numerique)."""
    if regle["mode"] == "identique":
        return [] if ref.read_bytes() == regen.read_bytes() else ["octets différents"]
    tolerance = float(regle["tolerance_abs"])
    if ref.suffix == ".json":
        return comparer_valeurs(json.loads(ref.read_text(encoding="utf-8")),
                                json.loads(regen.read_text(encoding="utf-8")), tolerance, ignorees)
    if ref.suffix == ".csv":
        return comparer_valeurs(_lire_csv(ref), _lire_csv(regen), tolerance, ignorees)
    raise ValueError(f"mode numerique non prévu pour {ref.suffix} ({ref.name})")


def regle_de(fichier: str, regles: list[dict]) -> dict | None:
    return next((r for r in regles if fnmatch.fnmatch(fichier, r["motif"])), None)


def comparer_dossiers(reference: Path, regenere: Path, configuration: dict) -> tuple[list[Ecart], list[str], int]:
    """Compare les fichiers de `reference` couverts par une règle.

    Renvoie (écarts, fichiers du périmètre sans règle, nombre de fichiers comparés).
    """
    regles, ignorees = configuration["regles"], set(configuration["cles_ignorees"])
    perimetre = tuple(configuration["perimetre"])
    ecarts, sans_regle, compares = [], [], 0
    for chemin in sorted(p for p in reference.rglob("*") if p.is_file()):
        nom = chemin.relative_to(reference).as_posix()
        if not nom.startswith(perimetre):
            continue
        regle = regle_de(nom, regles)
        if regle is None:
            sans_regle.append(nom)
            continue
        if regle["mode"] == "exclu":
            continue
        compares += 1
        autre = regenere / nom
        if not autre.is_file():
            ecarts.append(Ecart(nom, "absent du dossier régénéré"))
            continue
        ecarts += [Ecart(nom, d) for d in comparer_fichier(chemin, autre, regle, ignorees)]
    return ecarts, sans_regle, compares
