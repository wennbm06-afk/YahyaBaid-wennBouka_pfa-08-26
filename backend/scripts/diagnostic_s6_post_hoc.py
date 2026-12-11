"""S6 — Diagnostic POST HOC (ajouté après lecture des résultats ; ne change aucun verdict).

Pourquoi K_a = K_ref (et K_ab = K_b) dans l'analyse principale ? Voir backend/src/pfa08/evaluation/diagnostic_s6.py.
Usage : python backend/scripts/diagnostic_s6_post_hoc.py     Entrée : reports/s6/simulations.csv
Sortie : reports/s6/diagnostic_post_hoc.json
"""
import json
import sys
from pathlib import Path

import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.evaluation.diagnostic_s6 import part_differente, prior_max_apres_reussite  # noqa: E402
from pfa08.knowledge_tracing.configurations import charger_configurations  # noqa: E402

cfg = yaml.safe_load((RACINE_BACKEND / "configs/evaluation_s6.yaml").read_text(encoding="utf-8"))
cfg_rec = yaml.safe_load((RACINE_BACKEND / "configs/recommandation.yaml").read_text(encoding="utf-8"))
confs = charger_configurations(cfg)
df = pd.read_csv(RACINE_PROJET / "reports/s6/simulations.csv")

res = {"statut": "post hoc : analyse ajoutée après lecture des résultats ; aucun verdict modifié",
       "seuil_maitrise": cfg["seuil_maitrise"], "paliers_difficulte": cfg_rec["paliers_difficulte"],
       "part_apprenants_K_a_different_de_K_ref": {"|".join(map(str, k)): round(float(v), 3)
                                                  for k, v in part_differente(df, "K_a", "K_ref").items()},
       "part_apprenants_K_ab_different_de_K_b": {"|".join(map(str, k)): round(float(v), 3)
                                                 for k, v in part_differente(df, "K_ab", "K_b").items()},
       "prior_max_apres_une_reussite": {n: {f"depuis m < {palier}": round(prior_max_apres_reussite(confs[n].apriori, palier), 4)
                                            for palier in cfg_rec["paliers_difficulte"]} for n in ("K_ref", "K_b")}}
(RACINE_PROJET / "reports/s6/diagnostic_post_hoc.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(res, indent=2, ensure_ascii=False))
