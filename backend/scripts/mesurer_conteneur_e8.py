"""Mesures de l'étape E8.1 (docs/plan_bac_a_sable_e8.md) : coût du moteur « conteneur » sur ce poste.

Usage (depuis backend/) : python scripts/mesurer_conteneur_e8.py [répétitions, 10 par défaut]
Mesure, sans rien changer au démonstrateur :
  * démarrage seul : « docker run » d'un interpréteur qui affiche son heure (durée vue de l'hôte, et décalage entre
    l'horloge du conteneur et celle de l'hôte, au milieu de l'appel) ;
  * correction complète d'une bonne réponse de la banque (EX-C05-01) avec le moteur conteneur, puis avec le moteur
    processus : durée totale et verdict.
Réglages lus dans configs/demonstrateur.yaml (bac_a_sable) ; la marge technique est portée à MARGE_MESURE_S pour
mesurer la durée réelle au lieu d'un incident. Écrit reports/e8/mesures_e8_1.json (hors rejeu, voir rejeu.yaml).
"""
import json
import platform
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.domain_model.sandbox import executer  # noqa: E402
from pfa08.domain_model.sandbox_conteneur import executer_conteneur  # noqa: E402
from pfa08.tuteur.banque import charger_banque_demonstrateur  # noqa: E402

EXERCICE = "EX-C05-01"
MARGE_MESURE_S = 60.0
SORTIE = RACINE_PROJET / "reports/e8/mesures_e8_1.json"


def _resume(valeurs: list[float]) -> dict:
    return {"n": len(valeurs), "min": round(min(valeurs), 3), "mediane": round(statistics.median(valeurs), 3),
            "max": round(max(valeurs), 3)}


def _demarrage(image: str) -> tuple[float, float]:
    debut = time.time()
    sortie = subprocess.run(["docker", "run", "--rm", "--network", "none", image, "python", "-I", "-c",
                             "import time; print(repr(time.time()))"], capture_output=True, text=True, check=True)
    fin = time.time()
    return fin - debut, float(sortie.stdout.strip()) - (debut + fin) / 2


def principal(repetitions: int) -> int:
    bac = yaml.safe_load((RACINE_BACKEND / "configs/demonstrateur.yaml").read_text(encoding="utf-8"))["bac_a_sable"]
    conteneur = bac["conteneur"]
    ex = {e["id"]: e for e in charger_banque_demonstrateur()}[EXERCICE]
    limites = {"timeout_s": bac["limite_temps_s"], "cpu_s": bac["cpu_s"], "mem_mo": bac["memoire_mo"],
               "marge_s": MARGE_MESURE_S}
    demarrages, decalages, durees_c, durees_p, verdicts_c, verdicts_p = [], [], [], [], [], []
    for i in range(repetitions):
        duree, decalage = _demarrage(conteneur["image"])
        demarrages.append(duree)
        decalages.append(decalage)
        t = time.time()
        verdicts_c.append(executer_conteneur(ex["solution"], ex["tests"], conteneur, **limites).verdict)
        durees_c.append(time.time() - t)
        t = time.time()
        verdicts_p.append(executer(ex["solution"], ex["tests"], **limites).verdict)
        durees_p.append(time.time() - t)
        print(f"{i + 1}/{repetitions} : démarrage {duree:.2f} s, conteneur {durees_c[-1]:.2f} s ({verdicts_c[-1]}), "
              f"processus {durees_p[-1]:.2f} s ({verdicts_p[-1]})")
    version = subprocess.run(["docker", "version", "--format", "{{.Server.Version}}"], capture_output=True, text=True)
    resultat = {
        "date_execution_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "poste": {"systeme": platform.platform(), "docker": version.stdout.strip(), "python_hote": platform.python_version()},
        "image": conteneur["image"], "exercice": EXERCICE, "marge_mesure_s": MARGE_MESURE_S,
        "marge_technique_configuree_s": bac["marge_technique_s"],
        "demarrage_seul_s": _resume(demarrages), "decalage_horloge_s": _resume(decalages),
        "correction_conteneur_s": _resume(durees_c), "correction_processus_s": _resume(durees_p),
        "verdicts_conteneur": verdicts_c, "verdicts_processus": verdicts_p,
    }
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    SORTIE.write_text(json.dumps(resultat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in resultat.items() if k.endswith("_s")}, ensure_ascii=False, indent=2))
    print(f"écrit : {SORTIE}")
    return 0


if __name__ == "__main__":
    sys.exit(principal(int(sys.argv[1]) if len(sys.argv) > 1 else 10))
