"""S7 — Campagne unique du protocole scellé (docs/protocole_s7.md, commit 8632cdd) : D_E contre D_BKT.

Étapes (aucune logique ici : tout est dans backend/src/pfa08/), dans l'ordre du protocole §8 :
  0. fichiers scellés intacts (protocole, configuration) ; décisions R8 au scellement (phase 4) ;
  1. V1 : D_BKT rejouée sur les graines de S6 = reports/s6/simulations.csv, apprenant par apprenant ;
  2. V2 : invariant θ (mêmes choix et décisions du tuteur quand θ change, à réponses identiques) ;
  3. V3 : l'oracle atteint tout le noyau pour au moins 95 % des apprenants (simulateur principal, 400 pas) ;
     ARRÊT (code 2) au premier contrôle en échec : aucune simulation de la campagne, aucun résultat ;
  4. veto SC07-SC10 avec D_E(3, 2, 5) ; 5. campagne (45 combinaisons sans « arcs validés ») ; 6. analyses.
Usage :
  python backend/scripts/evaluer_s7.py [--processus N]          campagne unique -> reports/s7/  (accord du binôme)
  python backend/scripts/evaluer_s7.py --essai [--processus N]  contrôle de la chaîne : 2 apprenants par profil,
        20 pas, graines HORS protocole, SANS le veto ni V1 complet -> reports/s7_essai/ (non versionné ; chiffres
        sans valeur ; les contrôles y sont rapportés sans arrêter la chaîne)
Sorties : controles.json, simulations.csv, agregats.csv, resultats.json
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
from pfa08.evaluation import controles_s7 as ctl  # noqa: E402
from pfa08.evaluation.decision_s7 import agreger, analyse_principale, analyses_secondaires  # noqa: E402
from pfa08.recommendation.campagne_s7 import executer_campagne, plan_campagne, recommandeurs  # noqa: E402
from pfa08.recommendation.politiques import banque_controle  # noqa: E402

# Mode essai uniquement : effectifs réduits et graines hors protocole (le fichier scellé n'est pas modifié).
ESSAI = {"apprenants_par_profil": 2, "pas": 20, "pas_secondaire": 10, "base_graines": 900000, "tirages": 50,
         "v1_apprenants": 2}
APPRENANTS_V2 = [(0, 0), (1, 0), (2, 0)]      # un apprenant par profil pour l'invariant θ


def lire(chemin: str) -> dict:
    return yaml.safe_load((RACINE_BACKEND / chemin).read_text(encoding="utf-8"))


def ecrire(sortie: Path, nom: str, contenu) -> None:
    (sortie / nom).write_text(json.dumps(contenu, indent=2, ensure_ascii=False, default=str), encoding="utf-8")


def main() -> int:
    arg = argparse.ArgumentParser()
    arg.add_argument("--processus", type=int, default=1)
    arg.add_argument("--essai", action="store_true")
    a = arg.parse_args()

    cfg, cfg6, cfg_rec = lire("configs/evaluation_s7.yaml"), lire("configs/evaluation_s6.yaml"), lire("configs/recommandation.yaml")
    if a.essai:
        cfg = copy.deepcopy(cfg)
        cfg["apprenants_par_profil"] = ESSAI["apprenants_par_profil"]
        cfg["graines"] = dict(cfg["graines"], base=ESSAI["base_graines"])
        cfg["bootstrap"]["tirages"] = ESSAI["tirages"]
        cfg["phases"]["1_regle_parametres_fixes"].update(pas=ESSAI["pas"], pas_secondaire=ESSAI["pas_secondaire"])
    p1 = cfg["phases"]["1_regle_parametres_fixes"]
    sortie = RACINE_PROJET / ("reports/s7_essai" if a.essai else "reports/s7")
    sortie.mkdir(parents=True, exist_ok=True)
    ref = charger_referentiel(RACINE_BACKEND / "domain_model")
    banque = banque_controle(lire("domain_model/exercises/banque_controle.yaml"))
    controles: dict = {"statut": "essai de la chaîne, chiffres sans valeur" if a.essai else "campagne unique, protocole S7 (8632cdd)"}

    def arret(nom: str) -> int:
        controles["arret"] = nom
        ecrire(sortie, "controles.json", controles)
        print(f"ARRÊT : contrôle {nom} en échec ; aucun résultat S7 n'est produit.", flush=True)
        return 2

    # 0. Scellement
    controles["scellement"] = ctl.fichiers_scelles_intacts(RACINE_PROJET)
    if not controles["scellement"]["ok"]:
        return arret("scellement")
    n_decisions = ctl.decisions_r8_au_scellement(RACINE_PROJET)
    combinaisons, non_applicables = plan_campagne(cfg, arcs_valides=n_decisions > 0)
    controles["plan"] = {"combinaisons": len(combinaisons), "decisions_r8_au_scellement": n_decisions,
                         "non_applicables": non_applicables}
    print(f"Plan : {len(combinaisons)} combinaisons ; non applicables : {non_applicables}", flush=True)
    recs = recommandeurs(ref, banque, cfg_rec, cfg, combinaisons)

    # 1. V1
    t0 = time.time()
    controles["V1"] = ctl.controle_v1(ref, banque, cfg_rec, cfg, cfg6, pd.read_csv(RACINE_PROJET / "reports/s6/simulations.csv"),
                                      ESSAI["v1_apprenants"] if a.essai else None)
    print(f"V1 : {controles['V1']['ok']} ({time.time() - t0:.0f} s)", flush=True)
    if not controles["V1"]["ok"] and not a.essai:
        return arret("V1")
    # 2. V2
    t0 = time.time()
    controles["V2"] = ctl.controle_v2(ref, recs, cfg, combinaisons, APPRENANTS_V2, p1["pas"])
    print(f"V2 : {controles['V2']['ok']} ({time.time() - t0:.0f} s)", flush=True)
    if not controles["V2"]["ok"] and not a.essai:
        return arret("V2")
    # 3. V3 (oracle seul, avant la campagne)
    oracle = pd.DataFrame(executer_campagne(ref, banque, cfg_rec, cfg, [], p1["pas"], a.processus))
    controles["V3"] = ctl.controle_v3(oracle, cfg, p1["simulateur"])
    controles["V3_autres_simulateurs"] = {s: ctl.controle_v3(oracle, cfg, s) for s in cfg["simulateurs"] if s != p1["simulateur"]}
    print(f"V3 : {controles['V3']['ok']}", flush=True)
    if not controles["V3"]["ok"] and not a.essai:
        return arret("V3")
    # 4. Veto (hors essai : il fait partie de l'évaluation)
    if a.essai:
        controles["veto"] = {"ok": True, "detail": "non évalué en essai"}
    else:
        candidate = next(c for c in combinaisons if c.regle == "D_E" and c.n == cfg["regles"]["D_E"]["n"]
                         and c.d == cfg["regles"]["D_E"]["difficulte_min"] and c.e == cfg["regles"]["D_E"]["espacement"]
                         and c.apriori == p1["apriori"])
        controles["veto"] = ctl.veto_s7(lire("domain_model/scenarios_s6.yaml"), ref,
                                        recs[(candidate.regle, candidate.n, candidate.d, candidate.e, candidate.apriori)],
                                        cfg, ["P1", "P2"])
    ecrire(sortie, "controles.json", controles)

    # 5. Campagne
    t0 = time.time()
    df = pd.DataFrame(executer_campagne(ref, banque, cfg_rec, cfg, combinaisons, None, a.processus))
    print(f"Campagne : {len(df)} simulations ({time.time() - t0:.0f} s)", flush=True)
    df = pd.concat([df, oracle], ignore_index=True)
    df.to_csv(sortie / "simulations.csv", index=False)
    agreger(df).to_csv(sortie / "agregats.csv", index=False)

    # 6. Analyses
    principale = analyse_principale(df, cfg, controles["veto"]["ok"])
    res = {"statut": controles["statut"], "controles": controles, "principale": principale,
           "secondaires": analyses_secondaires(df, cfg, principale["contrastes"]["FM"]["direct"])}
    ecrire(sortie, "resultats.json", res)
    print(json.dumps({"verdict": principale["verdict"], "contrastes": principale["contrastes"]}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
