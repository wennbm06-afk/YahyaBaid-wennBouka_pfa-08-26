"""Tests des configurations du suivi S6 (knowledge_tracing/configurations.py) — correctif (b) et combinaison (a)+(b).

Vérifie la lecture du fichier scellé configs/evaluation_s6.yaml et la validation des a priori ; aucune évaluation.
"""
import copy
from pathlib import Path

import pytest
import yaml

from pfa08.knowledge_tracing.bkt import ParametresBKT
from pfa08.knowledge_tracing.configurations import charger_configurations, valider_apriori
from pfa08.knowledge_tracing.etat import mettre_a_jour
from pfa08.knowledge_tracing.regle_maitrise import PreuveDifficile

RACINE = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((RACINE / "configs/evaluation_s6.yaml").read_text(encoding="utf-8"))
CFG_S5 = yaml.safe_load((RACINE / "configs/recommandation.yaml").read_text(encoding="utf-8"))
CONFS = charger_configurations(CFG)


def test_quatre_configurations_dans_l_ordre_du_fichier():
    assert list(CONFS) == ["K_ref", "K_a", "K_b", "K_ab"]


def test_contenu_conforme_au_protocole():
    s5, prudents = ParametresBKT(**CFG_S5["bkt_apriori"]), ParametresBKT(0.1, 0.05, 0.3, 0.1)
    preuve = PreuveDifficile(difficulte_min=2, reussites_min=1)
    attendu = {"K_ref": (s5, None), "K_a": (s5, preuve), "K_b": (prudents, None), "K_ab": (prudents, preuve)}
    for nom, (apriori, p) in attendu.items():
        assert CONFS[nom].apriori == apriori and CONFS[nom].regle.preuve == p
        assert CONFS[nom].regle.seuil == CFG_S5["seuil_maitrise"]


def test_a_priori_prudents_plus_lents_a_conclure():
    # Propriété qualitative du correctif (b) : même suite de réussites, maîtrise toujours plus basse qu'en S5.
    s5, b = CONFS["K_ref"].apriori, CONFS["K_b"].apriori
    L5, Lb = s5.L0, b.L0
    for _ in range(10):
        L5, Lb = mettre_a_jour(L5, True, s5).l_prior_suivant, mettre_a_jour(Lb, True, b).l_prior_suivant
        assert Lb < L5


@pytest.mark.parametrize("valeurs", [(0.0, 0.1, 0.2, 0.1), (0.2, 1.0, 0.2, 0.1), (0.2, 0.1, 0.6, 0.5),
                                     (0.2, 0.1, 0.5, 0.5)])
def test_a_priori_invalides_refuses(valeurs):
    with pytest.raises(ValueError):
        valider_apriori(ParametresBKT(*valeurs))


def test_configuration_invalide_refusee_au_chargement():
    mauvais = copy.deepcopy(CFG)
    mauvais["configurations"]["K_b"]["apriori"]["G"] = 0.95
    with pytest.raises(ValueError):
        charger_configurations(mauvais)
