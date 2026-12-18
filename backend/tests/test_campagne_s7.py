"""Tests de la chaîne S7 avant la campagne (S8, étape C1) : plan, rejeu de S6, invariant θ, analyse, verdicts.

Aucun test n'exécute la campagne ni ne lit un résultat S7 : les simulations utilisent des graines HORS protocole
(base 900 000, comme l'essai) ou les graines de S6 (contrôle V1), et l'analyse est vérifiée sur des données
construites à la main. Paramètres lus dans configs/evaluation_s7.yaml (scellé, lu seulement).
"""
import copy
import random

import numpy as np
import pandas as pd
import pytest
import yaml

from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET
from pfa08.domain_model.graph import charger_referentiel
from pfa08.evaluation import controles_s7 as ctl
from pfa08.evaluation.decision_s7 import contraste, indices_stratifies, verdict_s7
from pfa08.recommendation.campagne_s7 import executer_campagne, plan_campagne, recommandeurs
from pfa08.recommendation.politiques import banque_controle
from pfa08.recommendation.simulation import derouler, profil_initial


def _lire(chemin):
    return yaml.safe_load((RACINE_BACKEND / chemin).read_text(encoding="utf-8"))


CFG = _lire("configs/evaluation_s7.yaml")
CFG_REC = _lire("configs/recommandation.yaml")
REF = charger_referentiel(RACINE_BACKEND / "domain_model")
BANQUE = banque_controle(_lire("domain_model/exercises/banque_controle.yaml"))


def _cfg_hors_protocole(apprenants=1, pas=30):
    c = copy.deepcopy(CFG)
    c["apprenants_par_profil"] = apprenants
    c["graines"] = dict(c["graines"], base=900000)
    c["phases"]["1_regle_parametres_fixes"].update(pas=pas, pas_secondaire=pas // 2)
    return c


# ---------------------------------------------------------------- plan et scellement

def test_plan_45_combinaisons_sans_arcs_valides():
    combinaisons, na = plan_campagne(CFG, arcs_valides=False)
    p1 = CFG["phases"]["1_regle_parametres_fixes"]
    assert na == ["arcs_obligatoires_valides"]
    assert len(combinaisons) == len(set(combinaisons)) == 45                    # protocole §9 : 47 - 2
    assert sum(c.pas == p1["pas"] for c in combinaisons) == 43
    assert sum(c.pas == p1["pas_secondaire"] for c in combinaisons) == 2
    assert sum(c.regle == "D_E" and c.apriori == "K_ref" and c.politique == "P2" and c.simulateur == "principal"
               and c.graphe == "livre" and c.pas == p1["pas"] for c in combinaisons) == 18     # grille de la phase 2


def test_fichiers_scelles_intacts_et_aucune_decision_r8_au_scellement():
    assert ctl.fichiers_scelles_intacts(RACINE_PROJET)["ok"]
    assert ctl.decisions_r8_au_scellement(RACINE_PROJET) == 0


# ---------------------------------------------------------------- contrôles V1 et V2

def test_v1_rejeu_de_s6_sur_un_apprenant_par_profil():
    r = ctl.controle_v1(REF, BANQUE, CFG_REC, CFG, _lire("configs/evaluation_s6.yaml"),
                        pd.read_csv(RACINE_PROJET / "reports/s6/simulations.csv"), apprenants=1)
    assert r["ok"] and r["apprenants"] == 3, r


def test_v2_invariant_theta_hors_protocole():
    cfg = _cfg_hors_protocole()
    combinaisons, _ = plan_campagne(cfg, arcs_valides=False)
    recs = recommandeurs(REF, BANQUE, CFG_REC, cfg, combinaisons)
    choix = [c for c in combinaisons if c.politique in ("P0", "P2") and c.simulateur == "principal"][:8]
    r = ctl.controle_v2(REF, recs, cfg, choix, [(0, 0), (2, 0)], 60)
    assert r["ok"] and r["verifications"] == 16, r


def test_la_comparaison_de_traces_detecte_une_difference_de_reponses():
    """Sensibilité du contrôle V2 : des réponses différentes donnent des traces différentes."""
    cfg = _cfg_hors_protocole()
    combinaisons, _ = plan_campagne(cfg, arcs_valides=False)
    c = combinaisons[0]
    rec = recommandeurs(REF, BANQUE, CFG_REC, cfg, [c])[(c.regle, c.n, c.d, c.e, c.apriori)]
    theta0 = profil_initial("debutant", REF, random.Random(900000))
    from pfa08.recommendation.campagne_s7 import apriori
    d1 = derouler(rec, REF, theta0, "P2", "livre", 40, 900001, apriori(cfg, "K_ref"), tracer=True)
    inverses = [not ok for _, ex, ok in d1.trace if ex is not None]
    d2 = derouler(rec, REF, theta0, "P2", "livre", 40, 900001, apriori(cfg, "K_ref"), reponses_imposees=inverses, tracer=True)
    assert d1.trace != d2.trace


def test_campagne_identique_quel_que_soit_le_nombre_de_processus():
    cfg = _cfg_hors_protocole(apprenants=1, pas=15)
    combinaisons = plan_campagne(cfg, arcs_valides=False)[0][:3]
    un = executer_campagne(REF, BANQUE, CFG_REC, cfg, combinaisons, 15, processus=1)
    deux = executer_campagne(REF, BANQUE, CFG_REC, cfg, combinaisons, 15, processus=2)
    assert pd.DataFrame(un).equals(pd.DataFrame(deux))
    ligne = un[0]
    assert ligne["TP"] + ligne["FP"] + ligne["FN"] + ligne["TN"] == len(REF.noyau)
    assert ligne["FM"] == ligne["FP"] and ligne["MR"] == ligne["TP"] + ligne["FN"]


# ---------------------------------------------------------------- analyse sur données construites

def _df(tp, fp, fn, tn, profils=("debutant", "lacunaire")):
    lignes = []
    for k, p in enumerate(profils):
        for i in range(len(tp)):
            lignes.append({"profil": p, "apprenant": i, "TP": tp[i], "FP": fp[i], "FN": fn[i], "TN": tn[i],
                           "MR": tp[i] + fn[i], "taux_arret_premature": 0.0, "taux_deja_maitrise": 0.0, "taux_reussite": 0.5})
    return pd.DataFrame(lignes)


def test_bootstrap_stratifie_garde_l_effectif_de_chaque_profil():
    profils = np.array(["a"] * 3 + ["b"] * 5)
    idx = indices_stratifies(profils, 200, 2027)
    assert idx.shape == (200, 8)
    assert (profils[idx[:, :3]] == "a").all() and (profils[idx[:, 3:]] == "b").all()
    assert (indices_stratifies(profils, 200, 2027) == idx).all()          # mêmes tirages à graine égale


def test_precision_rapport_de_sommes_et_non_definie_sans_declaration():
    a = _df(tp=[2, 0], fp=[0, 2], fn=[0, 0], tn=[13, 13])         # précision A = 4 / 8 = 0,5
    b = _df(tp=[0, 0], fp=[0, 0], fn=[2, 2], tn=[13, 13])         # aucune déclaration : non définie
    assert contraste(a, a, "precision", 100, 0.95, 2027)["A"] == 0.5
    c = contraste(a, b, "precision", 100, 0.95, 2027)
    assert c["B"] is None and c["direct"] is None and c["ic"] is None and c["tirages_non_definis"] == 100


def test_contraste_fm_moyenne_appariee():
    a = _df(tp=[0, 0], fp=[1, 3], fn=[0, 0], tn=[14, 12])
    b = _df(tp=[0, 0], fp=[4, 4], fn=[0, 0], tn=[11, 11])
    c = contraste(a, b, "FM", 500, 0.95, 2027)
    assert c["direct"] == pytest.approx(-2.0) and c["ic"][1] < 0


def test_appariement_rompu_refuse():
    a = _df(tp=[0, 0], fp=[1, 3], fn=[0, 0], tn=[14, 12])
    with pytest.raises(ValueError):
        contraste(a, a.iloc[1:], "FM", 10, 0.95, 2027)


@pytest.mark.parametrize("fm,pr,mr,veto,attendu", [
    ([-2, -1], [0.1, 0.3], [-0.4, 0.2], True, "efficace"),
    ([-2, -1], [0.1, 0.3], [-0.4, 0.2], False, "efficace mais veto violé : non retenu"),
    ([-2, -1], [-0.1, 0.3], [-0.4, 0.2], True, "partiel"),
    ([-2, -1], [0.1, 0.3], [-0.6, 0.2], True, "partiel"),             # borne basse ΔMR <= -0,5
    ([-2, -1], None, [-0.4, 0.2], True, "partiel"),                   # précision non définie
    ([-2, 0.5], [0.1, 0.3], [-0.4, 0.2], True, "inefficace"),
    ([0.1, 1], [0.1, 0.3], [-0.4, 0.2], True, "nuisible"),
    ([-2, -1], [0.1, 0.3], [-0.9, -0.6], True, "nuisible"),           # borne haute ΔMR < -0,5
])
def test_verdicts_du_protocole(fm, pr, mr, veto, attendu):
    c = {"FM": {"ic": fm}, "precision": {"ic": pr}, "MR": {"ic": mr}}
    assert verdict_s7(c, CFG["marge_non_inferiorite_MR"], veto)["verdict"] == attendu
