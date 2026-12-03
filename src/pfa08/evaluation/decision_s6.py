"""Analyse et décision de l'évaluation S6 : contrastes appariés par apprenant, verdicts, objectif du démonstrateur.

Jalon : S6, étape d'évaluation (docs/protocole_s6.md §5, scellé au commit 59cc427). Les seuils et niveaux viennent
de configs/evaluation_s6.yaml.
Contenu :
  * contraste_apparie   : moyenne des différences par apprenant + IC percentile bootstrap (apprenants rééchantillonnés) ;
  * verdict             : efficace / partiel / inefficace / nuisible, à partir des contrastes sur FM et MR ;
  * agreger             : moyennes par variante x horizon x mode x profil x configuration x politique ;
  * analyse_principale  : P2, livre, 400 pas, simulateur principal, 300 apprenants regroupés ; veto inclus ;
  * analyses_secondaires: mêmes contrastes, IC 95 %, sur les sous-ensembles prévus au §5 (descriptives).
Indicateurs (protocole §4.1) : MR = maitrisees_fin (theta >= 0,9) ; FM = faux_maitrises_fin (déclarée maîtrisée
par le tuteur alors que theta < 0,9).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

CLE_APPRENANT = ["profil", "apprenant"]


def contraste_apparie(d: np.ndarray, tirages: int, niveau: float, graine: int) -> dict:
    """Contraste apparié : d[j] = indicateur(config A) - indicateur(config B) pour l'apprenant j.

    Renvoie {"direct": moyenne de d, "ic": [bas, haut], "niveau": niveau}. IC percentile : quantiles (1 - niveau)/2
    et (1 + niveau)/2 des moyennes de `tirages` rééchantillonnages des apprenants avec remise.
    Le générateur est recréé à chaque appel avec la même graine : tous les contrastes d'un même ensemble
    d'apprenants utilisent les MÊMES tirages, ce qui les rend comparables et indépendants de l'ordre de calcul.
    """
    d = np.asarray(d, dtype=float)
    rng = np.random.default_rng(graine)
    moyennes = d[rng.integers(0, len(d), size=(tirages, len(d)))].mean(axis=1)
    a = (1 - niveau) / 2
    return {"direct": round(float(d.mean()), 4),
            "ic": [round(float(np.quantile(moyennes, a)), 4), round(float(np.quantile(moyennes, 1 - a)), 4)],
            "niveau": niveau}


def verdict(fm_ref_moyenne: float, c_fm: dict, c_mr: dict, reduction_min: float) -> dict:
    """Verdict d'un correctif (protocole §5).

    c_fm, c_mr : contrastes (correctif - K_ref) sur FM et MR, au format de contraste_apparie.
    Condition FM : IC entièrement < 0 ET baisse relative -direct / FM_ref >= reduction_min (si FM_ref = 0, la baisse
    relative n'est pas définie : condition non remplie). Condition MR : IC entièrement > 0.
    Nuisible : IC de ΔMR entièrement < 0 ou IC de ΔFM entièrement > 0 ; il prime sur « partiel » (précision
    d'interprétation consignée au journal AVANT l'exécution : un effet nuisible n'est pas un succès partiel).
    """
    nuisible = c_mr["ic"][1] < 0 or c_fm["ic"][0] > 0
    reduction = -c_fm["direct"] / fm_ref_moyenne if fm_ref_moyenne > 0 else None
    cond_fm = c_fm["ic"][1] < 0 and reduction is not None and reduction >= reduction_min
    cond_mr = c_mr["ic"][0] > 0
    if nuisible:
        v = "nuisible"
    elif cond_fm and cond_mr:
        v = "efficace"
    elif cond_fm or cond_mr:
        v = "partiel"
    else:
        v = "inefficace"
    return {"verdict": v, "condition_fm": bool(cond_fm), "condition_mr": bool(cond_mr),
            "reduction_relative_fm": None if reduction is None else round(float(reduction), 4)}


def agreger(df: pd.DataFrame) -> pd.DataFrame:
    """Moyennes descriptives des indicateurs, par variante, horizon, mode, profil, configuration et politique."""
    return (df.assign(noyau_atteint=df.pas_noyau_maitrise.notna())
            .groupby(["variante", "pas", "mode", "profil", "configuration", "politique"])
            .agg(MR=("maitrisees_fin", "mean"), FM=("faux_maitrises_fin", "mean"), noyau_atteint=("noyau_atteint", "mean"),
                 arret_premature=("taux_arret_premature", "mean"), deja_maitrise=("taux_deja_maitrise", "mean"),
                 reussite=("taux_reussite", "mean"), hors_portee=("taux_hors_portee", "mean"))
            .round(3).reset_index())


def _pivot(sous: pd.DataFrame, colonne: str) -> pd.DataFrame:
    """Une ligne par apprenant, une colonne par configuration (vérifie qu'il y a exactement une valeur par case)."""
    p = sous.pivot_table(index=CLE_APPRENANT, columns="configuration", values=colonne, aggfunc="count")
    if not (p == 1).all().all():
        raise ValueError("appariement rompu : chaque apprenant doit avoir une valeur par configuration")
    return sous.pivot(index=CLE_APPRENANT, columns="configuration", values=colonne)


def contrastes(sous: pd.DataFrame, paires: list[list[str]], tirages: int, niveau: float, graine: int) -> dict:
    """Contrastes appariés A - B sur FM et MR pour un sous-ensemble (une politique, un mode, un horizon, une variante)."""
    fm, mr = _pivot(sous, "faux_maitrises_fin"), _pivot(sous, "maitrisees_fin")
    res = {"apprenants": int(len(fm)), "moyennes": {c: {"FM": round(float(fm[c].mean()), 4), "MR": round(float(mr[c].mean()), 4)}
                                                   for c in fm.columns}}
    for a, b in paires:
        res[f"{a} - {b}"] = {"FM": contraste_apparie((fm[a] - fm[b]).to_numpy(), tirages, niveau, graine),
                             "MR": contraste_apparie((mr[a] - mr[b]).to_numpy(), tirages, niveau, graine)}
    return res


def _selection(df: pd.DataFrame, variante: str, pas: int, mode: str, politique: str) -> pd.DataFrame:
    s = df[(df.variante == variante) & (df.pas == pas) & (df["mode"] == mode) & (df.politique == politique)]
    if s.empty:
        raise ValueError(f"aucune simulation pour {variante}, {pas} pas, {mode}, {politique}")
    return s


def analyse_principale(df: pd.DataFrame, cfg: dict, veto: dict[str, bool]) -> dict:
    """Analyse principale du protocole §5 et verdict de chaque correctif.

    df   : toutes les simulations (lignes de campagne_s6) ; cfg : configs/evaluation_s6.yaml ;
    veto : {configuration: True si P1 et P2 respectent G1-G6 sur SC07-SC10}.
    Un correctif qui viole le veto ne peut pas être « efficace » : son verdict est rapporté avec veto_viole.
    """
    sim, bs, cr = cfg["simulation"], cfg["bootstrap"], cfg["criteres"]
    sous = _selection(df, "simulateur_principal", sim["pas_principal"], sim["mode_principal"], sim["politique_principale"])
    c = contrastes(sous, cfg["contrastes_principaux"], bs["tirages"], bs["niveau_ic"], cfg["graine"])
    ref = cfg["reference"]
    fm_ref = c["moyennes"][ref]["FM"]
    verdicts = {}
    for a, b in cfg["contrastes_principaux"]:
        v = verdict(fm_ref, c[f"{a} - {b}"]["FM"], c[f"{a} - {b}"]["MR"], cr["reduction_relative_faux_maitrises_min"])
        v["veto_respecte"] = bool(veto[a])
        if not veto[a] and v["verdict"] == "efficace":
            v["verdict"] = "efficace mais veto violé : non retenu"
        verdicts[a] = v
    obj = cr["objectif_demonstrateur"]
    arret = sous.groupby("configuration")["taux_arret_premature"].mean()
    objectif = {n: {"FM": m["FM"], "MR": m["MR"], "arret_premature": round(float(arret[n]), 4),
                    "atteint": bool(m["FM"] <= obj["faux_maitrises_max"] and m["MR"] >= obj["maitrisees_min"]
                                    and arret[n] <= obj["arret_premature_max"])}
                for n, m in c["moyennes"].items()}
    return {"perimetre": {"politique": sim["politique_principale"], "mode": sim["mode_principal"],
                          "pas": sim["pas_principal"], "variante": "simulateur_principal"},
            "contrastes": c, "verdicts": verdicts, "objectif_demonstrateur": objectif}


def analyses_secondaires(df: pd.DataFrame, cfg: dict) -> dict:
    """Analyses secondaires descriptives du protocole §5 (IC 95 %, sans effet sur le verdict)."""
    sim, bs = cfg["simulation"], cfg["bootstrap"]
    paires = cfg["contrastes_principaux"] + cfg["contrastes_secondaires"]
    res = {}
    for variante in ("simulateur_principal", "simulateur_robustesse"):
        for pas in [sim["pas_principal"]] + list(sim["pas_secondaires"]):
            if df[(df.variante == variante) & (df.pas == pas)].empty:
                continue
            for mode in sim["modes"]:
                for pol in sim["politiques"]:
                    sous = _selection(df, variante, pas, mode, pol)
                    res[f"{variante}|{pas}|{mode}|{pol}|tous"] = contrastes(sous, paires, bs["tirages"], 0.95, cfg["graine"])
                    for profil in sim["profils"]:
                        res[f"{variante}|{pas}|{mode}|{pol}|{profil}"] = contrastes(
                            sous[sous.profil == profil], paires, bs["tirages"], 0.95, cfg["graine"])
    return res
