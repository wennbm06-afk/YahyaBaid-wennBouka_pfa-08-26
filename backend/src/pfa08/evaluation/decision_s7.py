"""Analyse et décision de l'évaluation S7 : contrastes appariés, bootstrap stratifié par profil, verdicts.

Jalon : S8, étape C1 (18/12/2026) ; docs/protocole_s7.md §3, §6, §7 et §9, scellé le 16/12/2026 (commit 8632cdd).
Niveaux, tirages, graine, marge et seuils viennent de configs/evaluation_s7.yaml.
Contenu :
  * indices_stratifies : tirages du bootstrap, avec remise DANS chaque profil (même effectif par profil) ;
  * contraste          : A - B appariés par apprenant, pour une moyenne (FM, MR, taux) ou un rapport de sommes
                         (précision, rappel, spécificité, exactitude), IC percentile ;
  * verdict_s7         : efficace / partiel / inefficace / nuisible (§7), veto de non-régression compris ;
  * analyse_principale : S7-P (verdict, IC 98,33 %) et S7-S1 ;
  * analyses_secondaires : S7-S2 à S7-S6 (IC 95 %, descriptives : elles ne changent pas le verdict).
Rapports de sommes : un dénominateur nul (aucune déclaration, par exemple) rend la mesure non définie : valeur
directe None, et les tirages concernés sont exclus de l'IC et comptés (« tirages_non_definis »).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

CLE = ["profil", "apprenant"]
CHAMPS_COMBINAISON = ("regle", "n", "d", "e", "apriori", "politique", "graphe", "simulateur", "pas")
# Mesure -> ("moyenne", colonne) ou ("rapport", colonnes du numérateur, colonnes du dénominateur) — protocole §3.
MESURES = {
    "FM": ("moyenne", "FP"),
    "MR": ("moyenne", "MR"),
    "precision": ("rapport", ("TP",), ("TP", "FP")),
    "rappel": ("rapport", ("TP",), ("TP", "FN")),
    "specificite": ("rapport", ("TN",), ("TN", "FP")),
    "exactitude": ("rapport", ("TP", "TN"), ("TP", "FP", "FN", "TN")),
    "arret_premature": ("moyenne", "taux_arret_premature"),
    "deja_maitrise": ("moyenne", "taux_deja_maitrise"),
    "reussite": ("moyenne", "taux_reussite"),
}
PRINCIPALES = ("FM", "precision", "MR")
SECONDAIRES_S1 = ("rappel", "specificite", "exactitude", "arret_premature", "deja_maitrise", "reussite")


def indices_stratifies(profils: np.ndarray, tirages: int, graine: int) -> np.ndarray:
    """Matrice (tirages, N) d'indices : à chaque tirage, autant d'apprenants que le profil en compte, tirés avec
    remise dans ce profil. Générateur recréé à chaque appel : mêmes tirages pour une même population."""
    rng = np.random.default_rng(graine)
    idx = np.empty((tirages, len(profils)), dtype=int)
    debut = 0
    for p in pd.unique(profils):
        pos = np.flatnonzero(profils == p)
        idx[:, debut:debut + len(pos)] = rng.choice(pos, size=(tirages, len(pos)), replace=True)
        debut += len(pos)
    return idx


def _valeur(x: pd.DataFrame, mesure: str, idx: np.ndarray | None = None):
    """Valeur d'une mesure sur l'échantillon (idx None) ou sur chaque tirage (idx de forme (B, N))."""
    sorte, *cols = MESURES[mesure]
    if sorte == "moyenne":
        v = x[cols[0]].to_numpy(dtype=float)
        return float(v.mean()) if idx is None else v[idx].mean(axis=1)
    num = sum(x[c].to_numpy(dtype=float) for c in cols[0])
    den = sum(x[c].to_numpy(dtype=float) for c in cols[1])
    if idx is None:
        return None if den.sum() == 0 else float(num.sum() / den.sum())
    sn, sd = num[idx].sum(axis=1), den[idx].sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(sd > 0, sn / np.where(sd > 0, sd, 1), np.nan)


def apparier(a: pd.DataFrame, b: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aligne A et B sur les apprenants (une ligne par apprenant de chaque côté, mêmes apprenants)."""
    a, b = a.sort_values(CLE).reset_index(drop=True), b.sort_values(CLE).reset_index(drop=True)
    if a.duplicated(CLE).any() or b.duplicated(CLE).any() or not a[CLE].equals(b[CLE]) or a.empty:
        raise ValueError("appariement rompu : une ligne par apprenant, mêmes apprenants des deux côtés")
    return a, b


def contraste(a: pd.DataFrame, b: pd.DataFrame, mesure: str, tirages: int, niveau: float, graine: int) -> dict:
    """Contraste apparié A - B : valeur directe sur l'échantillon et IC percentile du bootstrap stratifié."""
    a, b = apparier(a, b)
    idx = indices_stratifies(a.profil.to_numpy(), tirages, graine)
    va, vb = _valeur(a, mesure), _valeur(b, mesure)
    direct = None if va is None or vb is None else va - vb
    d = _valeur(a, mesure, idx) - _valeur(b, mesure, idx)
    ok = d[~np.isnan(d)]
    q = (1 - niveau) / 2
    ic = None if len(ok) == 0 else [round(float(np.quantile(ok, q)), 4), round(float(np.quantile(ok, 1 - q)), 4)]
    arrondi = lambda v: None if v is None else round(float(v), 4)    # noqa: E731
    return {"A": arrondi(va), "B": arrondi(vb), "direct": arrondi(direct), "ic": ic, "niveau": niveau,
            "tirages_non_definis": int(len(d) - len(ok))}


def verdict_s7(c: dict, marge: float, veto_respecte: bool) -> dict:
    """Verdict du §7 à partir des contrastes FM, précision et MR (IC de la famille principale).

    Efficace : IC ΔFM < 0, IC Δprécision > 0, borne basse IC ΔMR > -marge. Partiel : IC ΔFM < 0 sans le reste,
    rien de nuisible. Inefficace : IC ΔFM non entièrement < 0, rien de nuisible. Nuisible (prioritaire) : IC ΔFM
    entièrement > 0 ou borne haute IC ΔMR < -marge. IC non défini : condition correspondante non remplie.
    Veto violé : « efficace » n'est pas retenu.
    """
    fm, pr, mr = (c[m]["ic"] for m in PRINCIPALES)
    nuisible = (fm is not None and fm[0] > 0) or (mr is not None and mr[1] < -marge)
    cond_fm = fm is not None and fm[1] < 0
    cond_pr = pr is not None and pr[0] > 0
    cond_mr = mr is not None and mr[0] > -marge
    if nuisible:
        v = "nuisible"
    elif cond_fm and cond_pr and cond_mr:
        v = "efficace" if veto_respecte else "efficace mais veto violé : non retenu"
    elif cond_fm:
        v = "partiel"
    else:
        v = "inefficace"
    return {"verdict": v, "condition_fm": bool(cond_fm), "condition_precision": bool(cond_pr),
            "condition_mr": bool(cond_mr), "nuisible": bool(nuisible), "veto_respecte": bool(veto_respecte)}


def selection(df: pd.DataFrame, **criteres) -> pd.DataFrame:
    """Lignes d'une combinaison (champs de Combinaison ; n, d, e à None pour D_BKT)."""
    m = pd.Series(True, index=df.index)
    for k, v in criteres.items():
        m &= df[k].isna() if v is None else (df[k] == v)
    s = df[m]
    if s.empty:
        raise ValueError(f"aucune simulation pour {criteres}")
    return s


def _base(cfg: dict) -> dict:
    p1 = cfg["phases"]["1_regle_parametres_fixes"]
    return {"apriori": p1["apriori"], "politique": p1["politique"], "graphe": p1["graphe"],
            "simulateur": p1["simulateur"], "pas": p1["pas"]}


def _de(cfg: dict) -> dict:
    r = cfg["regles"]["D_E"]
    return {"regle": "D_E", "n": r["n"], "d": r["difficulte_min"], "e": r["espacement"]}


BKT = {"regle": "D_BKT", "n": None, "d": None, "e": None}


def contrastes(a: pd.DataFrame, b: pd.DataFrame, mesures, cfg: dict, niveau: float) -> dict:
    bs = cfg["bootstrap"]
    return {m: contraste(a, b, m, bs["tirages"], niveau, bs["graine"]) for m in mesures}


def _premiers_pas(s: pd.DataFrame) -> dict:
    """Premier pas noyau atteint (θ) et premier « termine » : part renseignée et moyenne des valeurs renseignées."""
    res = {}
    for col in ("pas_noyau_maitrise", "premier_termine"):
        v = s[col].dropna()
        res[col] = {"part": round(float(s[col].notna().mean()), 4), "moyenne": None if v.empty else round(float(v.mean()), 2)}
    return res


def analyse_principale(df: pd.DataFrame, cfg: dict, veto_respecte: bool) -> dict:
    """S7-P (famille principale, IC 98,33 %, verdict) et S7-S1 (mesures secondaires, IC 95 %)."""
    base = _base(cfg)
    a, b = selection(df, **_de(cfg), **base), selection(df, **BKT, **base)
    c = contrastes(a, b, PRINCIPALES, cfg, float(cfg["famille_principale"]["niveau_ic"]))
    return {"perimetre": base, "apprenants": int(len(a)), "contrastes": c,
            "verdict": verdict_s7(c, float(cfg["marge_non_inferiorite_MR"]), veto_respecte),
            "S7-S1": {"contrastes": contrastes(a, b, SECONDAIRES_S1, cfg, float(cfg["niveau_ic_secondaire"])),
                      "premiers_pas": {"D_E": _premiers_pas(a), "D_BKT": _premiers_pas(b)}}}


def analyses_secondaires(df: pd.DataFrame, cfg: dict, principal_fm_direct: float | None) -> dict:
    """S7-S2 à S7-S6 du registre (§9), toutes à IC 95 %, descriptives."""
    niv, base, de = float(cfg["niveau_ic_secondaire"]), _base(cfg), _de(cfg)
    ph = cfg["phases"]
    res: dict = {}
    court = {**base, "pas": ph["1_regle_parametres_fixes"]["pas_secondaire"]}
    res["S7-S2"] = contrastes(selection(df, **de, **court), selection(df, **BKT, **court), PRINCIPALES, cfg, niv)
    a, b = selection(df, **de, **base), selection(df, **BKT, **base)
    res["S7-S3"] = {p: contrastes(a[a.profil == p], b[b.profil == p], PRINCIPALES, cfg, niv) for p in cfg["profils"]}
    g, points, stables = ph["2_parametres_regle_fixe"]["grille"], {}, 0
    for n in g["n"]:
        for d in g["difficulte_min"]:
            for e in g["espacement"]:
                c = contrastes(selection(df, regle="D_E", n=n, d=d, e=e, **base), b, PRINCIPALES, cfg, niv)
                stables += c["FM"]["ic"] is not None and c["FM"]["ic"][1] < 0
                points[f"D_E({n},{d},{e})"] = c
    res["S7-S4"] = {"points": points, "points_ic_fm_negatif": int(stables),
                    "stable": bool(stables >= int(ph["2_parametres_regle_fixe"]["stabilite_min_points"]))}
    p3, strates, signalees = ph["3_interactions"], {}, []
    for pol in p3["politiques"]:
        for ap in p3["apriori"]:
            for sim in p3["simulateurs"]:
                crit = {**base, "politique": pol, "apriori": ap, "simulateur": sim}
                sa, sb = selection(df, **de, **crit), selection(df, **BKT, **crit)
                for profil in [None] + list(cfg["profils"]):
                    xa, xb = (sa, sb) if profil is None else (sa[sa.profil == profil], sb[sb.profil == profil])
                    nom = f"{pol}|{ap}|{sim}|{profil or 'tous'}"
                    c = contrastes(xa, xb, PRINCIPALES, cfg, niv)
                    strates[nom] = c
                    ic = c["FM"]["ic"]
                    if principal_fm_direct is not None and principal_fm_direct < 0 and ic is not None and ic[0] > 0:
                        signalees.append(nom)
    res["S7-S5"] = {"strates": strates, "interactions_qualitatives": signalees}
    graphes, mes6 = {}, ("FM", "precision", "MR", "arret_premature")
    livre_de, livre_bkt = selection(df, **de, **base), selection(df, **BKT, **base)
    for graphe in sorted(set(df.graphe.dropna()) - {base["graphe"]}) + [base["graphe"]]:
        crit = {**base, "graphe": graphe}
        sa, sb = selection(df, **de, **crit), selection(df, **BKT, **crit)
        graphes[graphe] = {"D_E - D_BKT": contrastes(sa, sb, mes6, cfg, niv)}
        if graphe != base["graphe"]:
            graphes[graphe]["graphe - livre, D_E"] = contrastes(sa, livre_de, mes6, cfg, niv)
            graphes[graphe]["graphe - livre, D_BKT"] = contrastes(sb, livre_bkt, mes6, cfg, niv)
    res["S7-S6"] = graphes
    return res


def agreger(df: pd.DataFrame) -> pd.DataFrame:
    """Moyennes descriptives par combinaison et profil (hors oracle)."""
    s = df[df.regle != "Oracle"]
    return (s.groupby(["nom_regle", "apriori", "politique", "graphe", "simulateur", "pas", "profil"], dropna=False)
            .agg(FM=("FP", "mean"), MR=("MR", "mean"), TP=("TP", "mean"), FN=("FN", "mean"), TN=("TN", "mean"),
                 arret_premature=("taux_arret_premature", "mean"), deja_maitrise=("taux_deja_maitrise", "mean"),
                 reussite=("taux_reussite", "mean"), noyau_atteint=("pas_noyau_maitrise", lambda x: x.notna().mean()),
                 termine=("premier_termine", lambda x: x.notna().mean()))
            .round(3).reset_index())
