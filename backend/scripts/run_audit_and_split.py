"""Audit reproductible d'ASSISTments, nettoyage et partition par apprenant (R3, R4).

Usage : python backend/scripts/run_audit_and_split.py
Sorties :
  reports/audit/audit_brut.json, audit_nettoye.json, journal_nettoyage.csv,
  reports/audit/competences_nettoyees.csv, reports/audit/provenance.json
  data/processed/interactions.csv
  data/splits/{train,val,test}_users.csv, data/splits/partition_resume.json
"""
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.data.assistments import (  # noqa: E402
    auditer, charger_brut, nettoyer, partitionner_apprenants, sha256, verifier_partition,
)

cfg = yaml.safe_load((RACINE_BACKEND / "configs/data.yaml").read_text(encoding="utf-8"))
fichier = RACINE_PROJET / cfg["corpus"]["fichier"]   # chemin de configs/data.yaml, relatif à la racine du projet
out = RACINE_PROJET / "reports/audit"
out.mkdir(parents=True, exist_ok=True)

empreinte = sha256(fichier)
if empreinte != cfg["corpus"]["sha256"]:
    sys.exit(f"Empreinte SHA-256 inattendue : {empreinte}. Mauvaise édition du corpus ?")

brut = charger_brut(fichier, cfg["corpus"]["encodage"])
audit_brut = auditer(brut)
(out / "audit_brut.json").write_text(json.dumps(audit_brut, ensure_ascii=False, indent=2), encoding="utf-8")

n = cfg["nettoyage"]
propre, journal = nettoyer(brut, n["supprimer_skill_manquant"], n["garder_original_seulement"],
                           tuple(n["dedoublonner_sur"]), tuple(n["tri"]))
pd.DataFrame(journal).to_csv(out / "journal_nettoyage.csv", index=False)
audit_propre = auditer(propre)
(out / "audit_nettoye.json").write_text(json.dumps(audit_propre, ensure_ascii=False, indent=2), encoding="utf-8")

par_comp = (propre.groupby(["skill_id"]).agg(nom=("skill_name", "first"), interactions=("correct", "size"),
                                             apprenants=("user_id", "nunique"), taux_reussite=("correct", "mean"))
            .sort_values("interactions", ascending=False).round(4))
par_comp.to_csv(out / "competences_nettoyees.csv")

(RACINE_PROJET / "data/processed").mkdir(parents=True, exist_ok=True)
propre.to_csv(RACINE_PROJET / "data/processed/interactions.csv", index=False)

p = cfg["partition"]
parts = partitionner_apprenants(propre["user_id"], tuple(p["proportions"].values()), p["graine"])
erreurs = verifier_partition(parts, propre["user_id"])
if erreurs:
    sys.exit("Partition invalide : " + "; ".join(erreurs))
(RACINE_PROJET / "data/splits").mkdir(parents=True, exist_ok=True)
resume = {"graine": p["graine"], "unite": p["unite"], "controle_intersections": "OK (aucun apprenant partagé)"}
for nom, ids in parts.items():
    pd.DataFrame({"user_id": ids}).to_csv(RACINE_PROJET / f"data/splits/{nom}_users.csv", index=False)
    sous = propre[propre["user_id"].isin(ids)]
    resume[nom] = {"apprenants": int(len(ids)), "interactions": int(len(sous)),
                   "taux_reussite": round(float(sous["correct"].mean()), 4)}
(RACINE_PROJET / "data/splits/partition_resume.json").write_text(json.dumps(resume, ensure_ascii=False, indent=2), encoding="utf-8")

provenance = {
    "corpus": cfg["corpus"]["nom"], "edition": cfg["corpus"]["edition"], "sha256": empreinte,
    "source_telechargement": cfg["corpus"]["source_telechargement"],
    "source_officielle": cfg["corpus"]["source_officielle"],
    "date_execution_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "python": platform.python_version(), "pandas": pd.__version__,
}
(out / "provenance.json").write_text(json.dumps(provenance, ensure_ascii=False, indent=2), encoding="utf-8")

print(json.dumps({"journal": journal, "partition": resume}, ensure_ascii=False, indent=2))
