"""Tests de la campagne S6 (recommendation/campagne_s6.py) : graines, appariement, déterminisme, parallélisme.

Effectifs minuscules et graines HORS protocole (base 900 000) : rien de l'évaluation scellée n'est exécuté.
"""
import copy

import yaml

from pfa08.chemins import RACINE_BACKEND
from pfa08.domain_model.graph import charger_referentiel
from pfa08.knowledge_tracing.configurations import charger_configurations
from pfa08.recommendation.campagne_s6 import ORACLE, executer_campagne, graine_apprenant
from pfa08.recommendation.politiques import banque_controle
from pfa08.recommendation.simulation import G_SIM, S_SIM, p_juste

REF = charger_referentiel(RACINE_BACKEND / "domain_model")
CFG_REC = yaml.safe_load((RACINE_BACKEND / "configs/recommandation.yaml").read_text(encoding="utf-8"))
CFG = yaml.safe_load((RACINE_BACKEND / "configs/evaluation_s6.yaml").read_text(encoding="utf-8"))
BANQUE = banque_controle(yaml.safe_load((RACINE_BACKEND / "domain_model/exercises/banque_controle.yaml").read_text(encoding="utf-8")))
CONFS = charger_configurations(CFG)
SIM = copy.deepcopy(CFG["simulation"])
SIM.update(apprenants_par_profil=1, politiques=["P0", "P2"], modes=["livre"])
SIM["graines"] = dict(SIM["graines"], base=900000)


def test_graine_apprenant_selon_le_protocole():
    g = {"base": 600000, "pas_profil": 10000, "espacement": 3}
    assert graine_apprenant(g, 0, 0) == 600000 and graine_apprenant(g, 2, 99) == 620297


def test_valeurs_par_defaut_du_simulateur_inchangees():
    assert p_juste(0.4, 2) == p_juste(0.4, 2, G_SIM, S_SIM) and (G_SIM, S_SIM) == (0.10, 0.05)
    assert p_juste(0.4, 2, 0.2, 0.1) != p_juste(0.4, 2)


def test_campagne_appariee_et_complete():
    lignes = executer_campagne(REF, BANQUE, CFG_REC, CONFS, SIM, 15, "simulateur_principal")
    # 3 profils x 1 apprenant x (4 configurations x 1 mode x 2 politiques + oracle)
    assert len(lignes) == 3 * (4 * 2 + 1)
    assert sum(li["configuration"] == ORACLE for li in lignes) == 3
    graines = {(li["profil"], li["apprenant"]): li["graine"] for li in lignes}
    assert len(set(graines.values())) == 3 and all(g >= 900000 for g in graines.values())


def test_campagne_deterministe_et_independante_du_parallelisme():
    a = executer_campagne(REF, BANQUE, CFG_REC, CONFS, SIM, 15, "simulateur_robustesse", processus=1)
    b = executer_campagne(REF, BANQUE, CFG_REC, CONFS, SIM, 15, "simulateur_robustesse", processus=2)
    assert a == b
