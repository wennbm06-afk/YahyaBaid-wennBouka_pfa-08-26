"""Instantané de non-régression de l'API (S8, étape A4) : prendre ou comparer.

Usage (depuis la racine du dépôt) :
  python backend/scripts/instantane_api.py prendre     écrit reports/rejeu/api/instantane.json et openapi.json
  python backend/scripts/instantane_api.py comparer    rejoue les 49 appels ; code de sortie 0 si tout est
                                                       identique à l'instantané versionné, 1 sinon (écarts listés)
Entrées : backend/configs/instantane_api.yaml (appels) ; chemins de sortie : section api de backend/configs/rejeu.yaml.
Logique : pfa08/rejeu/instantane.py. Reprendre l'instantané n'est légitime qu'après un changement VOULU de l'API,
consigné au journal (par exemple l'étape B3, POST /recommandations).
"""
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.rejeu.instantane import comparer_instantanes, prendre_instantane  # noqa: E402

config = yaml.safe_load((RACINE_BACKEND / "configs/rejeu.yaml").read_text(encoding="utf-8"))["api"]
appels = yaml.safe_load((RACINE_PROJET / config["appels"]).read_text(encoding="utf-8"))["appels"]
fichier_instantane, fichier_openapi = RACINE_PROJET / config["instantane"], RACINE_PROJET / config["openapi"]


def ecrire(chemin: Path, contenu) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(contenu, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


action = sys.argv[1] if len(sys.argv) > 1 else ""
if action not in ("prendre", "comparer"):
    sys.exit(__doc__)
reponses, openapi = prendre_instantane(appels, tuple(config.get("champs_variables", ())))
if action == "prendre":
    ecrire(fichier_instantane, reponses)
    ecrire(fichier_openapi, openapi)
    print(f"{len(reponses)} appels enregistrés dans {fichier_instantane.relative_to(RACINE_PROJET)} ; "
          f"schéma dans {fichier_openapi.relative_to(RACINE_PROJET)}")
else:
    # Relecture par JSON des deux côtés : même normalisation (tuples, clés) que l'instantané écrit.
    actuel = json.loads(json.dumps(reponses))
    ecarts = comparer_instantanes(json.loads(fichier_instantane.read_text(encoding="utf-8")), actuel,
                                  json.loads(fichier_openapi.read_text(encoding="utf-8")), json.loads(json.dumps(openapi)))
    print(f"{len(actuel)} appels rejoués ; écarts : {len(ecarts)}")
    for e in ecarts:
        print(f"  - {e}")
    sys.exit(1 if ecarts else 0)
