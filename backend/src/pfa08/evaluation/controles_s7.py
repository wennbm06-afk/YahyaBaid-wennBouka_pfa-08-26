"""Contrôles de validité de la campagne S7, à passer AVANT toute lecture des résultats (protocole S7 §8).

Jalon : S8, étape C1 (18/12/2026) ; docs/protocole_s7.md, scellé le 16/12/2026 (commit 8632cdd).
Contenu :
  * fichiers_scelles_intacts : protocole et configuration S7 identiques à leur version du commit de scellement ;
  * decisions_r8_au_scellement : nombre de décisions de l'encadrant dans la grille R8 au scellement (phase 4) ;
  * controle_v1   : D_BKT rejouée sur les graines de S6 redonne, apprenant par apprenant, faux_maitrises_fin et
                    maitrisees_fin de reports/s6/simulations.csv (tolérance 0) ;
  * controle_v2   : invariant θ (simulation_s7.invariant_theta) sur des apprenants et combinaisons donnés ;
  * controle_v3   : l'oracle atteint tout le noyau pour au moins la part fixée d'apprenants.
Chaque contrôle renvoie {"ok": bool, ...détails} ; l'appelant arrête la campagne au premier échec.
"""
from __future__ import annotations

import random
import subprocess
from pathlib import Path

import pandas as pd

from pfa08.domain_model.graph import Referentiel
from pfa08.knowledge_tracing.regle_maitrise import RegleMaitrise
from pfa08.recommendation.campagne_s7 import MODES_GRAPHE, Combinaison, apriori
from pfa08.recommendation.politiques import Exercice, Recommandeur
from pfa08.recommendation.simulation import profil_initial, simuler
from pfa08.recommendation.simulation_s7 import invariant_theta

COMMIT_SCELLEMENT = "8632cdd"
FICHIERS_SCELLES = ("docs/protocole_s7.md", "backend/configs/evaluation_s7.yaml")
GRILLE_R8 = "docs/grille_relecture_arcs_r8.csv"


def _git_show(racine: Path, chemin: str) -> str:
    return subprocess.run(["git", "show", f"{COMMIT_SCELLEMENT}:{chemin}"], cwd=racine, check=True,
                          capture_output=True, text=True, encoding="utf-8").stdout


def fichiers_scelles_intacts(racine: Path) -> dict:
    """Compare les fichiers scellés à leur contenu au commit de scellement (fins de ligne normalisées)."""
    ecarts = [f for f in FICHIERS_SCELLES
              if (racine / f).read_text(encoding="utf-8").replace("\r\n", "\n") != _git_show(racine, f).replace("\r\n", "\n")]
    return {"ok": not ecarts, "commit": COMMIT_SCELLEMENT, "ecarts": ecarts}


def decisions_r8_au_scellement(racine: Path) -> int:
    """Nombre de lignes de la grille R8, au commit de scellement, dont la décision de l'encadrant est remplie."""
    import csv
    import io
    lignes = csv.DictReader(io.StringIO(_git_show(racine, GRILLE_R8)))
    return sum(1 for li in lignes if (li.get("decision_encadrant") or "").strip())


def controle_v1(ref: Referentiel, banque: list[Exercice], cfg_rec: dict, cfg_s7: dict, cfg_s6: dict,
                reference: pd.DataFrame, apprenants: int | None = None) -> dict:
    """V1 : rejeu de D_BKT (K_ref, P2, livré, 400 pas, simulateur principal) sur les graines de S6.

    reference : reports/s6/simulations.csv ; apprenants : effectif par profil (None : celui de S6, soit tous).
    Compare, pour chaque apprenant, les colonnes fixées par configs/evaluation_s7.yaml (tolérance 0).
    """
    v1, sim6 = cfg_s7["controles"]["V1_non_regression"], cfg_s6["simulation"]
    bruit = cfg_s7["simulateurs"][v1["simulateur"]]
    bkt = apriori(cfg_s7, v1["configuration"])
    rec = Recommandeur(ref, banque, cfg_rec, regle=RegleMaitrise(float(cfg_s7["regles"]["D_BKT"]["seuil"])), apriori=bkt)
    ref6 = reference[(reference.variante == "simulateur_principal") & (reference.pas == v1["pas"])
                     & (reference["mode"] == MODES_GRAPHE[v1["graphe"]]) & (reference.politique == v1["politique"])
                     & (reference.configuration == v1["configuration"])].set_index(["profil", "apprenant"])
    ecarts, n = [], 0
    for k, profil in enumerate(sim6["profils"]):
        for i in range(apprenants or sim6["apprenants_par_profil"]):
            g = sim6["graines"]["base"] + sim6["graines"]["pas_profil"] * k + sim6["graines"]["espacement"] * i
            theta0 = profil_initial(profil, ref, random.Random(g))
            r = simuler(rec, ref, theta0, v1["politique"], MODES_GRAPHE[v1["graphe"]], v1["pas"], g + 1, bkt,
                        bruit["G_SIM"], bruit["S_SIM"])
            attendu = ref6.loc[(profil, i)]
            n += 1
            for col in v1["colonnes"]:
                if abs(float(getattr(r, col)) - float(attendu[col])) > float(v1["tolerance"]):
                    ecarts.append(f"{profil} {i} {col} : S6 {attendu[col]}, rejeu {getattr(r, col)}")
    return {"ok": not ecarts, "apprenants": n, "ecarts": ecarts[:20], "nombre_ecarts": len(ecarts)}


def controle_v2(ref: Referentiel, recs: dict[tuple, Recommandeur], cfg: dict, combinaisons: list[Combinaison],
                apprenants: list[tuple[int, int]], pas: int) -> dict:
    """V2 : invariant θ pour chaque (apprenant, combinaison) donné.

    L'autre θ est celui d'un autre apprenant (profil suivant, même rang), tiré avec sa propre graine : une valeur
    réaliste et différente. apprenants : couples (k, i) ; pas : horizon du contrôle.
    """
    from pfa08.recommendation.campagne_s7 import graine_apprenant
    echecs, n = [], 0
    profils = cfg["profils"]
    for k, i in apprenants:
        g = graine_apprenant(cfg["graines"], k, i)
        theta0 = profil_initial(profils[k], ref, random.Random(g))
        k2 = (k + 1) % len(profils)
        autre = profil_initial(profils[k2], ref, random.Random(graine_apprenant(cfg["graines"], k2, i)))
        for c in combinaisons:
            bruit = cfg["simulateurs"][c.simulateur]
            n += 1
            if not invariant_theta(recs[(c.regle, c.n, c.d, c.e, c.apriori)], ref, theta0, autre, c.politique,
                                   MODES_GRAPHE[c.graphe], pas, g + 1, apriori(cfg, c.apriori),
                                   bruit["G_SIM"], bruit["S_SIM"]):
                echecs.append(f"profil {k} apprenant {i} {c.nom_regle} {c.politique} {c.apriori} {c.graphe}")
    return {"ok": not echecs, "verifications": n, "echecs": echecs}


def controle_v3(oracle: pd.DataFrame, cfg: dict, simulateur: str) -> dict:
    """V3 : part des apprenants pour qui l'oracle atteint tout le noyau (pas_noyau_maitrise renseigné).

    oracle : lignes de l'oracle (une par apprenant et simulateur) ; simulateur : celui sur lequel porte l'arrêt.
    """
    o = oracle[oracle.simulateur == simulateur]
    part = float(o.pas_noyau_maitrise.notna().mean()) if len(o) else 0.0
    seuil = float(cfg["controles"]["V3_oracle_noyau_atteint_min"])
    return {"ok": bool(len(o) and part >= seuil), "simulateur": simulateur, "part": round(part, 4), "seuil": seuil,
            "apprenants": int(len(o))}


def veto_s7(scn_s6: dict, ref: Referentiel, rec: Recommandeur, cfg: dict, politiques: list[str]) -> dict:
    """Veto de non-régression (§7) : sur les scénarios scellés listés (SC07-SC10), les politiques déterministes
    (P1, P2) respectent G1-G6 dans 100 % des recommandations avec la règle candidate.

    rec : recommandeur portant D_E(3, 2, 5) et les a priori K_ref ; contexte et propriétés : scenarios_s6.py, où
    « maîtrisée » suit la règle du recommandeur évalué.
    """
    from pfa08.recommendation.scenarios_s6 import contexte_s6, verifier_s6
    v = cfg["veto"]
    lignes = []
    for s in scn_s6["recommandation"]:
        if s["id"] not in v["scenarios"]:
            continue
        ctx = contexte_s6(s, ref, scn_s6["seuil_maitrise"])
        for pol in politiques:
            r = rec.recommander(ctx, pol)
            ecarts = [e for e in verifier_s6(r, ctx, s, ref, rec) if e.startswith("G")]
            lignes.append({"scenario": s["id"], "politique": pol, "ecarts_G": ecarts})
    conformes = sum(not li["ecarts_G"] for li in lignes)
    part = conformes / len(lignes) if lignes else 0.0
    return {"ok": bool(lignes and part >= float(v["conformite"])), "part": round(part, 4), "detail": lignes}
