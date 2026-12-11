"""S5 — Évaluation de R0, R1, R2 sur les scénarios de contrôle S1-S8 (propriétés P1-P6).

R0 étant aléatoire, il est évalué sur 500 tirages par scénario ; R1 et R2 sont déterministes.
Depuis S6, le backend nomme ces politiques P0, P1, P2 et refuse les anciens noms : ce script reproduit S5,
il appelle donc le backend avec les noms P (politiques.NOMS_S5) mais garde les étiquettes R0-R2 dans ses
sorties, pour que reports/s5/ reste identique octet pour octet (journal du 03/12/2026).
Usage : python backend/scripts/run_recommandation.py     Sortie : reports/s5/scenarios.csv, scenarios.json
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.domain_model.graph import charger_referentiel  # noqa: E402
from pfa08.recommendation.politiques import NOMS_S5, Recommandeur, banque_controle  # noqa: E402
from pfa08.recommendation.scenarios import contexte, verifier  # noqa: E402

cfg = yaml.safe_load((RACINE_BACKEND / "configs/recommandation.yaml").read_text(encoding="utf-8"))
scn = yaml.safe_load((RACINE_BACKEND / "domain_model/scenarios_recommandation.yaml").read_text(encoding="utf-8"))
ref = charger_referentiel(RACINE_BACKEND / "domain_model")
banque = banque_controle(yaml.safe_load((RACINE_BACKEND / "domain_model/exercises/banque_controle.yaml").read_text(encoding="utf-8")))
rec = Recommandeur(ref, banque, cfg)
seuil = scn["seuil_maitrise"]
TIRAGES_R0 = 500

lignes, exemples = [], {}
for s in scn["scenarios"]:
    ctx = contexte(s, ref)
    for pol in ("R0", "R1", "R2"):
        n = TIRAGES_R0 if pol == "R0" else 1
        rng = random.Random(cfg["graine"])
        echecs, conformes = Counter(), 0
        for _ in range(n):
            r = rec.recommander(ctx, NOMS_S5[pol], rng)
            ko = verifier(r, ctx, s, ref, seuil)
            conformes += not ko
            echecs.update(ko)
        lignes.append({"scenario": s["id"], "politique": pol, "tirages": n, "taux_conforme": round(conformes / n, 3),
                       "ecarts": "; ".join(f"{k} ({v / n:.0%})" for k, v in sorted(echecs.items())) or "—",
                       "exemple": (f"{r.exercice.id}" if r.exercice else r.statut)})
        if pol != "R0":
            exemples[f"{s['id']}-{pol}"] = {"statut": r.statut, "exercice": r.exercice.id if r.exercice else None,
                                             "justification": r.justification}

t = pd.DataFrame(lignes)
out = RACINE_PROJET / "reports/s5"
out.mkdir(parents=True, exist_ok=True)
t.to_csv(out / "scenarios.csv", index=False)
resume = t.groupby("politique").apply(lambda g: {"scenarios_conformes": int((g.taux_conforme == 1).sum()),
                                                 "scenarios": int(len(g)),
                                                 "taux_moyen": round(float(g.taux_conforme.mean()), 3)},
                                      include_groups=False).to_dict()
(out / "scenarios.json").write_text(json.dumps({"resume": resume, "detail": lignes, "justifications": exemples},
                                               indent=2, ensure_ascii=False), encoding="utf-8")
pd.set_option("display.width", 200)
print(t.to_string(index=False))
print(json.dumps(resume, indent=2))
