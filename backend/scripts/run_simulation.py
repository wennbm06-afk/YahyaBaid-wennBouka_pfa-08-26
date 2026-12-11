"""S5 — Comparaison descriptive de R0, R1, R2 face à des apprenants simulés indépendants de BKT.

3 profils x 100 apprenants x 2 modes de graphe x 150 pas, plus un tuteur oracle (connaît theta)
qui sert de contrôle de validité du simulateur (ajouté après la première exécution, voir rapport n° 5). Les mêmes apprenants et les mêmes tirages
de réponses servent aux trois politiques (comparaison appariée). IC 95 % par bootstrap sur les apprenants.
Usage : python backend/scripts/run_simulation.py [pas]   (150 par défaut : analyse principale)
  400 pas : analyse EXPLORATOIRE décidée après la lecture des résultats à 150 pas (horizon jugé trop court).
Sortie : reports/s5/simulation[_<pas>].csv, simulation[_<pas>].json
Depuis S6, le backend nomme les politiques P0, P1, P2 et refuse les anciens noms : ce script reproduit S5, il
appelle donc le backend avec les noms P (politiques.NOMS_S5) mais garde les étiquettes R0-R2 dans ses sorties
(journal du 03/12/2026). Les tirages ne dépendent que des graines, jamais du nom de la politique.
"""
import json
import random
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.domain_model.graph import charger_referentiel  # noqa: E402
from pfa08.knowledge_tracing.bkt import ParametresBKT  # noqa: E402
from pfa08.recommendation.politiques import NOMS_S5, Recommandeur, banque_controle  # noqa: E402
from pfa08.recommendation.simulation import profil_initial, simuler, simuler_oracle  # noqa: E402

PROFILS, MODES, POLITIQUES = ["debutant", "intermediaire", "lacunaire"], ["livre", "strict"], ["R0", "R1", "R2"]
N, B = 100, 2000
PAS = int(sys.argv[1]) if len(sys.argv) > 1 else 150
SUF = "" if PAS == 150 else f"_{PAS}"
cfg = yaml.safe_load((RACINE_BACKEND / "configs/recommandation.yaml").read_text(encoding="utf-8"))
ref = charger_referentiel(RACINE_BACKEND / "domain_model")
rec = Recommandeur(ref, banque_controle(yaml.safe_load((RACINE_BACKEND / "domain_model/exercises/banque_controle.yaml").read_text())), cfg)
bkt = ParametresBKT(**cfg["bkt_apriori"])

lignes = []
for p in PROFILS:
    for i in range(N):
        graine = 1000 * PROFILS.index(p) + i
        theta0 = profil_initial(p, ref, random.Random(graine))
        for mode in MODES:
            for pol in POLITIQUES:
                r = simuler(rec, ref, theta0, NOMS_S5[pol], mode, PAS, graine, bkt)
                lignes.append({"profil": p, "apprenant": i, "mode": mode, "politique": pol, **asdict(r)})
            lignes.append({"profil": p, "apprenant": i, "mode": mode, "politique": "Oracle",
                           **asdict(simuler_oracle(ref, theta0, PAS, graine))})
    print(p, "ok", flush=True)

t = pd.DataFrame(lignes)
out = RACINE_PROJET / "reports/s5"
out.mkdir(parents=True, exist_ok=True)
t.to_csv(out / f"simulation{SUF}.csv", index=False)

agg = (t.assign(noyau_atteint=t.pas_noyau_maitrise.notna())
        .groupby(["mode", "profil", "politique"])
        .agg(maitrisees_fin=("maitrisees_fin", "mean"), noyau_atteint=("noyau_atteint", "mean"),
             pas_median=("pas_noyau_maitrise", "median"), hors_portee=("taux_hors_portee", "mean"),
             deja_maitrise=("taux_deja_maitrise", "mean"), reussite=("taux_reussite", "mean"),
             arret_premature=("taux_arret_premature", "mean"), faux_maitrises=("faux_maitrises_fin", "mean"))
        .round(3).reset_index())

rng = np.random.default_rng(42)
contrastes = []
for mode in MODES:
    for p in PROFILS:
        w = t[(t["mode"] == mode) & (t.profil == p)].pivot(index="apprenant", columns="politique", values="maitrisees_fin")
        for a, b in [("R2", "R1"), ("R2", "R0"), ("R1", "R0")]:
            d = (w[a] - w[b]).to_numpy()
            bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(B)]
            contrastes.append({"mode": mode, "profil": p, "contraste": f"{a} - {b}", "delta_maitrisees": round(float(d.mean()), 3),
                               "ic95": [round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)]})

(out / f"simulation{SUF}.json").write_text(json.dumps({"parametres": {"apprenants_par_profil": N, "pas": PAS, "bootstrap": B, "statut": "principale" if PAS == 150 else "exploratoire (post hoc)"},
                                                 "agregats": agg.to_dict(orient="records"), "contrastes": contrastes},
                                                indent=2, ensure_ascii=False), encoding="utf-8")
pd.set_option("display.width", 250)
print(agg.to_string(index=False))
print(pd.DataFrame(contrastes).to_string(index=False))
