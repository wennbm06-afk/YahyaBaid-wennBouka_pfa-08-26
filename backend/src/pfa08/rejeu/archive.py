"""Archive autonome d'un commit et contrôle de niveau 1 (empreintes SHA-256).

Rôle :
  * creer_archive : ZIP du dépôt à un commit COMPLET (40 caractères hexadécimaux), produit par `git archive`,
    donc sans fichier non suivi ; on y ajoute INVENTAIRE_SHA256.csv (une ligne par fichier), VERSIONS.txt
    (Python, Node, npm, système, de la machine qui archive) et LISEZMOI_ARCHIVE.md (commandes de rejeu).
    Les journaux et les verrous de versions (backend/requirements-lock.txt, frontend/package-lock.json) et tout
    reports/ sont versionnés : ils y sont donc. Les données brutes (data/raw/, data/processed/) ne le sont pas :
    le LISEZMOI donne leur source et leur empreinte.
  * controler_niveau_1 : (a) intégrité : chaque fichier de l'archive a l'empreinte de l'inventaire, sans fichier
    en trop ni manquant ; (b) historique : les fichiers listés dans reports/rejeu/empreintes.csv (empreintes du
    30/11/2026) sont comparés à ceux de l'archive, chemins traduits selon la correspondance de configs/rejeu.yaml.
    Un écart historique n'est pas une erreur en soi : un fichier a pu évoluer depuis (le journal le dit). Le
    contrôle le RAPPORTE, sans juger.
Rien n'est signé ni daté au nom de quelqu'un : la date écrite est celle de la création, en UTC.
"""
from __future__ import annotations

import csv
import hashlib
import io
import platform
import re
import subprocess
import sys
import zipfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

INVENTAIRE = "INVENTAIRE_SHA256.csv"
VERSIONS = "VERSIONS.txt"
LISEZMOI = "LISEZMOI_ARCHIVE.md"
AJOUTS = (INVENTAIRE, VERSIONS, LISEZMOI)      # fichiers ajoutés par l'archiveur, hors inventaire
COMMIT_COMPLET = re.compile(r"[0-9a-f]{40}")


class ArchiveRefusee(ValueError):
    """Commit abrégé, inconnu, ou archive incohérente."""


def sha256(octets: bytes) -> str:
    return hashlib.sha256(octets).hexdigest()


def _commande(args: list[str], racine: Path) -> str:
    """Sortie d'une commande, ou « absent » si l'outil n'est pas installé."""
    try:
        return subprocess.run(args, cwd=racine, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "absent"


def versions(racine: Path) -> str:
    """Versions de la machine qui archive (le rejeu du 23/11 a les siennes dans reports/rejeu/environnement.txt)."""
    npm = "npm.cmd" if sys.platform == "win32" else "npm"
    return "\n".join([
        f"date_creation_utc={datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
        f"python={sys.version.split()[0]}",
        f"node={_commande(['node', '--version'], racine)}",
        f"npm={_commande([npm, '--version'], racine)}",
        f"systeme={platform.platform()}",
        f"git={_commande(['git', '--version'], racine)}",
    ]) + "\n"


def creer_archive(racine: Path, commit: str, sortie: Path, lisezmoi: str) -> Path:
    """Écrit pfa08_<commit[:12]>.zip dans `sortie` et renvoie son chemin.

    racine : racine du dépôt git ; commit : identifiant complet ; lisezmoi : texte du LISEZMOI (le script le
    compose à partir de configs/rejeu.yaml). Lève ArchiveRefusee si le commit est abrégé ou inconnu.
    """
    if not COMMIT_COMPLET.fullmatch(commit):
        raise ArchiveRefusee("commit complet attendu (40 caractères hexadécimaux), pas un identifiant abrégé")
    if _commande(["git", "cat-file", "-t", commit], racine) != "commit":
        raise ArchiveRefusee(f"commit inconnu du dépôt : {commit}")
    # core.autocrlf=false : les octets du dépôt, sans conversion des fins de ligne (Windows convertirait en CRLF,
    # et les empreintes ne correspondraient plus à celles calculées sous Linux).
    brut = subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "core.eol=lf", "archive", "--format=zip", commit],
                          cwd=racine, capture_output=True, check=True).stdout
    sortie.mkdir(parents=True, exist_ok=True)
    chemin = sortie / f"pfa08_{commit[:12]}.zip"
    lignes = []
    with zipfile.ZipFile(io.BytesIO(brut)) as source, zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED) as cible:
        for info in source.infolist():
            if info.is_dir():
                continue
            octets = source.read(info)
            cible.writestr(info, octets)
            lignes.append((info.filename, len(octets), sha256(octets)))
        tampon = io.StringIO()
        ecrivain = csv.writer(tampon, lineterminator="\n")
        ecrivain.writerow(["fichier", "octets", "sha256"])
        ecrivain.writerows(sorted(lignes))
        cible.writestr(INVENTAIRE, tampon.getvalue())
        cible.writestr(VERSIONS, f"commit={commit}\n" + versions(racine))
        cible.writestr(LISEZMOI, lisezmoi)
    return chemin


def traduire(chemin: str, existe, correspondance: dict[str, str]) -> str:
    """Chemin historique traduit selon la correspondance, SEULEMENT s'il n'existe pas tel quel.

    existe : fonction chemin -> bool. Un commit antérieur au 11/12/2026 garde configs/ et domain_model/.
    """
    if existe(chemin):
        return chemin
    for ancien, nouveau in correspondance.items():
        if chemin.startswith(ancien):
            return nouveau + chemin[len(ancien):]
    return chemin


@dataclass
class RapportNiveau1:
    """Résultat du contrôle de niveau 1. integre : aucune anomalie d'intégrité."""
    fichiers: int = 0
    anomalies_integrite: list[str] = field(default_factory=list)
    historique: list[dict] = field(default_factory=list)      # une ligne par fichier de empreintes.csv

    @property
    def integre(self) -> bool:
        return not self.anomalies_integrite


def controler_niveau_1(archive: Path, fichier_historique: str, correspondance: dict[str, str]) -> RapportNiveau1:
    """Contrôle d'intégrité de l'archive, puis comparaison aux empreintes historiques qu'elle contient."""
    rapport = RapportNiveau1()
    with zipfile.ZipFile(archive) as z:
        noms = {i.filename for i in z.infolist() if not i.is_dir()}
        if INVENTAIRE not in noms:
            raise ArchiveRefusee(f"{INVENTAIRE} absent de l'archive")
        inventaire = {r["fichier"]: r["sha256"] for r in csv.DictReader(io.StringIO(z.read(INVENTAIRE).decode("utf-8")))}
        contenus = noms - set(AJOUTS)
        rapport.fichiers = len(contenus)
        for nom in sorted(contenus - set(inventaire)):
            rapport.anomalies_integrite.append(f"fichier hors inventaire : {nom}")
        for nom in sorted(set(inventaire) - contenus):
            rapport.anomalies_integrite.append(f"fichier de l'inventaire absent : {nom}")
        for nom in sorted(contenus & set(inventaire)):
            if sha256(z.read(nom)) != inventaire[nom]:
                rapport.anomalies_integrite.append(f"empreinte différente de l'inventaire : {nom}")
        if fichier_historique in inventaire:
            for r in csv.DictReader(io.StringIO(z.read(fichier_historique).decode("utf-8"))):
                actuel = traduire(r["fichier"], inventaire.__contains__, correspondance)
                if actuel not in inventaire:
                    etat = "absent de l'archive (non versionné)"
                else:
                    etat = "identique" if inventaire[actuel] == r["sha256"] else "différent"
                rapport.historique.append({"fichier_historique": r["fichier"], "fichier_archive": actuel, "etat": etat})
    return rapport
