"""Archive autonome d'un commit et contrôle du rejeu à deux niveaux (S8, étape A4 ; action E1 de l'expertise S7).

Usage (depuis la racine du dépôt) :
  python backend/scripts/archiver.py creer <commit complet> <dossier de sortie>
      ZIP du commit + INVENTAIRE_SHA256.csv + VERSIONS.txt + LISEZMOI_ARCHIVE.md
  python backend/scripts/archiver.py verifier <archive.zip>
      niveau 1 : intégrité (inventaire) et empreintes historiques (reports/rejeu/empreintes.csv)
  python backend/scripts/archiver.py preparer <archive.zip> <dossier de travail>
      extrait l'archive deux fois : reference/ (intacte) et regenere/ (sorties à régénérer supprimées)
  python backend/scripts/archiver.py comparer <dossier de travail>
      niveau 2, après le rejeu lancé dans regenere/ : comparaison avec les tolérances de configs/rejeu.yaml
Code de sortie : 0 si le contrôle ne trouve aucun écart, 1 sinon. Logique : pfa08/rejeu/.
Ce script ne signe ni ne date rien au nom de quiconque : le procès-verbal (docs/pv_rejeu.md) le fait à la main.
"""
import csv
import hashlib
import sys
import zipfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.rejeu.archive import ArchiveRefusee, controler_niveau_1, creer_archive, sha256, traduire  # noqa: E402
from pfa08.rejeu.comparaison import comparer_dossiers, regle_de  # noqa: E402

CONFIG = yaml.safe_load((RACINE_BACKEND / "configs/rejeu.yaml").read_text(encoding="utf-8"))
N1, N2 = CONFIG["niveau_1"], CONFIG["regeneration"]

LISEZMOI = """# Archive du projet PFA 08 — commit {commit}

Archive produite par `backend/scripts/archiver.py` (S8, étape A4). Elle contient le dépôt à ce commit
(fichiers versionnés seulement), et trois fichiers ajoutés :

- `INVENTAIRE_SHA256.csv` : empreinte SHA-256 et taille de chaque fichier du dépôt archivé ;
- `VERSIONS.txt` : versions de Python, Node, npm, git et du système de la machine qui a créé l'archive ;
- ce fichier.

Versions figées : `backend/requirements-lock.txt` (environnement Python complet du rejeu du 23/11/2026) et
`frontend/package-lock.json`. Journaux : `reports/rejeu/` (rejeu du 23/11, tests PostgreSQL de S8).

## Contrôle de niveau 1 : empreintes

    python backend/scripts/archiver.py verifier <cette archive.zip>

Intégrité de chaque fichier par rapport à l'inventaire, puis comparaison avec les empreintes historiques
(`{historique}`). Un écart historique est rapporté sans être jugé : un fichier a pu évoluer depuis le 30/11/2026
(voir `docs/journal_decisions.md`).

## Contrôle de niveau 2 : régénération

Tolérances fixées le 16/12/2026, avant toute régénération : `backend/configs/rejeu.yaml`.

    python backend/scripts/archiver.py preparer <cette archive.zip> <dossier>
    # données brutes (non versionnées) : voir docs/rejeu.md, étape 1, dans <dossier>/regenere/data/raw/
    cd <dossier>/regenere && {commande}      # {duree}
    python backend/scripts/archiver.py comparer <dossier>

## Non-régression de l'API

    python backend/scripts/instantane_api.py comparer      # 38 appels et schéma OpenAPI (reports/rejeu/api/)

## Tests

    cd backend && python -m pytest -q                      # tests PostgreSQL : bash backend/scripts/pg_local.sh
"""


def creer(commit: str, sortie: str) -> int:
    texte = LISEZMOI.format(commit=commit, historique=N1["historique"], commande=N2["commande"], duree=N2["duree_annoncee"])
    chemin = creer_archive(RACINE_PROJET, commit, Path(sortie), texte)
    print(f"archive : {chemin}\nSHA-256 de l'archive : {sha256(chemin.read_bytes())}")
    return 0


def verifier(archive: str) -> int:
    r = controler_niveau_1(Path(archive), N1["historique"], N1["correspondance_chemins"])
    print(f"Niveau 1 — {archive}\n  intégrité : {r.fichiers} fichiers, anomalies : {len(r.anomalies_integrite)}")
    for a in r.anomalies_integrite:
        print(f"    - {a}")
    etats = {}
    for h in r.historique:
        etats.setdefault(h["etat"], []).append(h["fichier_archive"])
    print(f"  empreintes historiques ({N1['historique']}) : {len(r.historique)} fichiers")
    for etat, fichiers in sorted(etats.items()):
        print(f"    {etat} : {len(fichiers)}")
        if etat != "identique":
            for f in fichiers:
                print(f"      {f}")
    return 0 if r.integre else 1


def preparer(archive: str, dossier: str) -> int:
    racine = Path(dossier)
    reference, regenere = racine / "reference", racine / "regenere"
    if racine.exists() and any(racine.iterdir()):
        sys.exit(f"{racine} n'est pas vide : choisir un dossier neuf")
    for cible in (reference, regenere):
        with zipfile.ZipFile(archive) as z:
            z.extractall(cible)
    supprimes = 0
    for chemin in sorted(p for p in regenere.rglob("*") if p.is_file()):
        nom = chemin.relative_to(regenere).as_posix()
        regle = regle_de(nom, N2["regles"]) if nom.startswith(tuple(N2["perimetre"])) else None
        if regle is not None and regle["mode"] != "exclu":
            chemin.unlink()
            supprimes += 1
    print(f"reference/ et regenere/ extraits dans {racine} ; {supprimes} sorties supprimées de regenere/ avant le rejeu")
    return 0


def comparer(dossier: str) -> int:
    racine = Path(dossier)
    ecarts, sans_regle, compares = comparer_dossiers(racine / "reference", racine / "regenere", N2)
    # Fichiers non versionnés (données) : comparés aux empreintes historiques, chemins traduits.
    historiques = []
    with open(racine / "reference" / N1["historique"], encoding="utf-8", newline="") as f:
        for ligne in csv.DictReader(f):
            nom = traduire(ligne["fichier"], lambda c: (racine / "reference" / c).exists(), N1["correspondance_chemins"])
            if (racine / "reference" / nom).exists():
                continue
            regenere = racine / "regenere" / nom
            etat = ("absent" if not regenere.is_file() else
                    "identique" if hashlib.sha256(regenere.read_bytes()).hexdigest() == ligne["sha256"] else "différent")
            historiques.append((nom, etat))
    print(f"Niveau 2 — {compares} fichiers comparés, écarts : {len(ecarts)}")
    for e in ecarts:
        print(f"  - {e.fichier} : {e.detail}")
    print(f"  fichiers du périmètre sans règle (non comparés) : {len(sans_regle)}")
    for f in sans_regle:
        print(f"    {f}")
    print("  fichiers non versionnés, comparés aux empreintes historiques :")
    for nom, etat in historiques:
        print(f"    {nom} : {etat}")
    ko = ecarts or sans_regle or any(e != "identique" for _, e in historiques)
    return 1 if ko else 0


if __name__ == "__main__":
    commandes = {"creer": (creer, 2), "verifier": (verifier, 1), "preparer": (preparer, 2), "comparer": (comparer, 1)}
    if len(sys.argv) < 2 or sys.argv[1] not in commandes or len(sys.argv) - 2 != commandes[sys.argv[1]][1]:
        sys.exit(__doc__)
    fonction, _ = commandes[sys.argv[1]]
    try:
        sys.exit(fonction(*sys.argv[2:]))
    except ArchiveRefusee as erreur:
        sys.exit(f"refusé : {erreur}")
