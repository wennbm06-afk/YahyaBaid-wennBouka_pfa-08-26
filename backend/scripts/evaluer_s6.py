"""S6 — Évaluation unique des correctifs (a), (b), (a)+(b) sur le protocole scellé (docs/protocole_s6.md).

Étapes (aucune logique métier ici : tout est dans backend/src/pfa08/) :
  1. scénarios SC01-SC10 pour K_ref, K_a, K_b, K_ab ; contrôle des résultats connus avant scellement ;
     ARRÊT (code 2) si l'un d'eux ne sort pas comme prévu, avant toute simulation ;
  2. simulations : simulateur principal à 400 et 150 pas, variante de robustesse à 400 pas ;
  3. analyse principale (verdicts) et analyses secondaires, écrites telles quelles.
Usage :
  python backend/scripts/evaluer_s6.py [--processus N]          évaluation complète -> reports/s6/
  python backend/scripts/evaluer_s6.py --essai [--processus N]  contrôle de la chaîne : 2 apprenants par profil, 20 pas,
                                                        graines HORS protocole, SANS les scénarios scellés
                                                        -> reports/s6_essai/ (chiffres sans valeur, non versionnés ;
                                                        ne dévoile rien de l'évaluation)
Sorties : scenarios.csv, simulations.csv, agregats.csv, resultats.json
"""
import argparse
import copy
import json
import sys
import time
from pathlib import Path

import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.domain_model.graph import charger_referentiel  # noqa: E402
from pfa08.evaluation.decision_s6 import agreger, analyse_principale, analyses_secondaires  # noqa: E402
from pfa08.knowledge_tracing.configurations import charger_configurations  # noqa: E402
from pfa08.recommendation.campagne_s6 import executer_campagne, recommandeurs_par_configuration  # noqa: E402
from pfa08.recommendation.politiques import banque_controle  # noqa: E402
from pfa08.recommendation.scenarios_s6 import ecarts_au_connu, evaluer_scenarios  # noqa: E402

# Mode essai uniquement : effectifs réduits et graines hors protocole (le fichier scellé n'est pas modifié).
ESSAI = {"apprenants_par_profil": 2, "pas_principal": 20, "pas_secondaires": [10], "base_graines": 900000, "tirages": 50}


def lire(chemin: str) -> dict:
    return yaml.safe_load((RACINE_BACKEND / chemin).read_text(encoding="utf-8"))


def main() -> int:
    arg = argparse.ArgumentParser()
    arg.add_argument("--processus", type=int, default=1)
    arg.add_argument("--essai", action="store_true")
    a = arg.parse_args()

    cfg, cfg_rec, scn = lire("configs/evaluation_s6.yaml"), lire("configs/recommandation.yaml"), lire("domain_model/scenarios_s6.yaml")
    if a.essai:
        cfg = copy.deepcopy(cfg)
        s = cfg["simulation"]
        s.update(apprenants_par_profil=ESSAI["apprenants_par_profil"], pas_principal=ESSAI["pas_principal"],
                 pas_secondaires=ESSAI["pas_secondaires"])
        s["graines"] = dict(s["graines"], base=ESSAI["base_graines"])
        cfg["bootstrap"]["tirages"] = ESSAI["tirages"]
    sortie = RACINE_PROJET / ("reports/s6_essai" if a.essai else "reports/s6")
    sortie.mkdir(parents=True, exist_ok=True)
    ref = charger_referentiel(RACINE_BACKEND / "domain_model")
    banque = banque_controle(lire("domain_model/exercises/banque_controle.yaml"))
    confs = charger_configurations(cfg)
    sim = cfg["simulation"]

    # 1. Scénarios et contrôle des résultats connus d'avance (sautés en essai : ils font partie de l'évaluation)
    if a.essai:
        lignes_scn, veto = [], {n: True for n in confs}
    else:
        recs = recommandeurs_par_configuration(ref, banque, cfg_rec, confs)
        lignes_scn = evaluer_scenarios(scn, ref, recs, confs, ["P1", "P2"])
        pd.DataFrame(lignes_scn).to_csv(sortie / "scenarios.csv", index=False)
        desaccords = ecarts_au_connu(lignes_scn, scn)
        if desaccords:
            print("ARRÊT : résultats connus avant scellement non retrouvés :")
            print("\n".join("  " + d for d in desaccords))
            return 2
        veto = {n: all(li["veto_ok"] for li in lignes_scn if li["configuration"] == n and li["partie"] == "B")
                for n in confs}
        print("Scénarios : résultats connus retrouvés ; veto G1-G6 :", veto, flush=True)

    # 2. Simulations
    plan = [(sim["pas_principal"], "simulateur_principal")] + \
           [(p, "simulateur_principal") for p in sim["pas_secondaires"]] + \
           [(sim["pas_principal"], "simulateur_robustesse")]
    lots = []
    for pas, variante in plan:
        t0 = time.time()
        lots += executer_campagne(ref, banque, cfg_rec, confs, sim, pas, variante, a.processus)
        print(f"{variante}, {pas} pas : {time.time() - t0:.0f} s", flush=True)
    df = pd.DataFrame(lots)
    df.to_csv(sortie / "simulations.csv", index=False)
    agreger(df).to_csv(sortie / "agregats.csv", index=False)

    # 3. Analyses
    statut = "essai de la chaîne, chiffres sans valeur" if a.essai else "évaluation unique, protocole S6 scellé (59cc427)"
    res = {"statut": statut, "principale": analyse_principale(df, cfg, veto), "veto_G1_G6": veto,
           "scenarios": lignes_scn, "secondaires": analyses_secondaires(df, cfg)}
    (sortie / "resultats.json").write_text(json.dumps(res, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps({"verdicts": res["principale"]["verdicts"], "moyennes": res["principale"]["contrastes"]["moyennes"]},
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
