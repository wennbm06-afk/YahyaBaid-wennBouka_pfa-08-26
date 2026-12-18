"""S8, C2 — Comparaison descriptive des trois ordres de prérequis du mode objectif, sur les mêmes états.

Plan fixé avant exécution : configs/comparaison_c2.yaml (états, graines, ordres, mesures). Aucun verdict.
Usage : python backend/scripts/comparer_ordres_c2.py   -> reports/c2/ (comparaison.csv, resume.json)
La logique est dans backend/src/pfa08/tuteur/comparaison_ordres.py et ordre_prerequis.py.
"""
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.domain_model.graph import charger_referentiel  # noqa: E402
from pfa08.recommendation.politiques import Exercice, Recommandeur  # noqa: E402
from pfa08.tuteur.banque import charger_banque_demonstrateur  # noqa: E402
from pfa08.tuteur.comparaison_ordres import comparer, resumer  # noqa: E402
from pfa08.tuteur.objectif import ParametresObjectif  # noqa: E402


def lire(chemin: str) -> dict:
    return yaml.safe_load((RACINE_BACKEND / chemin).read_text(encoding="utf-8"))


def main() -> int:
    cfg, conf, demo = lire("configs/comparaison_c2.yaml"), lire("configs/recommandation.yaml"), lire("configs/demonstrateur.yaml")
    ref = charger_referentiel(RACINE_BACKEND / "domain_model")
    banque = [Exercice(e["id"], e["competence"], e["difficulte"]) for e in charger_banque_demonstrateur()]
    rec = Recommandeur(ref, banque, conf)                       # K_ref, règle du démonstrateur (seuil seul)
    o = demo["objectif"]
    parametres = ParametresObjectif(tuple(o["types_arcs_chemin"]), int(o["nb_prerequis_proposes"]), str(o["ordre_prerequis"]))
    df = comparer(rec, ref, conf, cfg, parametres)
    sortie = RACINE_PROJET / "reports/c2"
    sortie.mkdir(parents=True, exist_ok=True)
    df.to_csv(sortie / "comparaison.csv", index=False)
    resume = {"statut": "comparaison descriptive, plan configs/comparaison_c2.yaml (18/12/2026), aucun verdict",
              **resumer(df, cfg["mesures"])}
    (sortie / "resume.json").write_text(json.dumps(resume, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(resume["tous"], indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
