"""Tests de la règle D_E (knowledge_tracing/regle_espacee.py) — S8, étape C1, protocole S7 §2.2.

Les cas sont construits à la main sur la banque de contrôle (SYN-<compétence>-<difficulté>) ; les paramètres
D_E(3, 2, 5) sont lus dans configs/evaluation_s7.yaml (scellé, lu seulement).
"""
import pytest
import yaml

from pfa08.chemins import RACINE_BACKEND
from pfa08.knowledge_tracing.regle_espacee import RegleReussitesEspacees

CFG = yaml.safe_load((RACINE_BACKEND / "configs/evaluation_s7.yaml").read_text(encoding="utf-8"))
D_E = RegleReussitesEspacees.depuis_config(CFG["regles"]["D_E"])
META = {f"SYN-{c}-{d}": (c, d) for c in ("C05", "C06") for d in (1, 2, 3)}
AUTRE = ("SYN-C06-1", False)          # tentative sur une autre compétence : un pas, sans effet sur C05


def _espace(*tentatives, ecart=None):
    """Historique où chaque tentative est séparée de la suivante par (ecart - 1) tentatives sur une autre compétence."""
    ecart = D_E.espacement if ecart is None else ecart
    h = []
    for t in tentatives:
        h.append(t)
        h.extend([AUTRE] * (ecart - 1))
    return h


def test_parametres_scelles():
    assert (D_E.n, D_E.difficulte_min, D_E.espacement, D_E.derniere_tentative_reussie) == (3, 2, 5, True)
    assert D_E.nom == "D_E(3, 2, 5)"


def test_trois_reussites_espacees_suffisent():
    assert D_E.maitrisees({}, _espace(*[("SYN-C05-2", True)] * 3), META) == {"C05"}


def test_reussites_massees_ne_comptent_qu_une_fois():
    h = [("SYN-C05-2", True)] * 3
    assert D_E.reussites_comptees(h, META) == {"C05": 1}
    assert D_E.maitrisees({}, h, META) == set()


def test_ecart_de_rang_egal_a_e_suffit_et_e_moins_un_non():
    assert D_E.reussites_comptees(_espace(*[("SYN-C05-2", True)] * 3, ecart=5), META) == {"C05": 3}
    assert D_E.reussites_comptees(_espace(*[("SYN-C05-2", True)] * 3, ecart=4), META)["C05"] == 2


def test_comptage_glouton():
    # rangs 0, 3, 5, 10 : 0 compté, 3 refusé (écart 3), 5 compté (écart 5), 10 compté : 3 réussites comptées.
    h = [AUTRE] * 11
    for rang in (0, 3, 5, 10):
        h[rang] = ("SYN-C05-3", True)
    assert D_E.reussites_comptees(h, META) == {"C05": 3}


def test_difficulte_insuffisante_ignoree():
    assert D_E.maitrisees({}, _espace(*[("SYN-C05-1", True)] * 3), META) == set()


def test_echec_recent_retire_la_declaration():
    h = _espace(*[("SYN-C05-2", True)] * 3) + [("SYN-C05-3", False)]
    assert D_E.maitrisees({}, h, META) == set()
    assert D_E.maitrisees({}, h + [("SYN-C05-2", True)], META) == {"C05"}


def test_echec_facile_recent_ne_retire_rien():
    h = _espace(*[("SYN-C05-2", True)] * 3) + [("SYN-C05-1", False)]
    assert D_E.maitrisees({}, h, META) == {"C05"}


def test_exercice_hors_banque_compte_comme_pas_seulement():
    h = [("SYN-C05-2", True)] + [("INCONNU", True)] * 4 + [("SYN-C05-2", True)] + [("INCONNU", True)] * 4 + [("SYN-C05-2", True)]
    assert D_E.maitrisees({}, h, META) == {"C05"}


def test_l_estimation_bkt_est_ignoree():
    h = _espace(*[("SYN-C05-2", True)] * 3)
    assert D_E.maitrisees({"C05": 0.0}, h, META) == D_E.maitrisees({"C05": 1.0}, h, META) == {"C05"}


def test_recommandeur_accepte_la_regle():
    from pfa08.domain_model.graph import charger_referentiel
    from pfa08.recommendation.politiques import Recommandeur, banque_controle
    cfg_rec = yaml.safe_load((RACINE_BACKEND / "configs/recommandation.yaml").read_text(encoding="utf-8"))
    banque = banque_controle(yaml.safe_load((RACINE_BACKEND / "domain_model/exercises/banque_controle.yaml")
                                            .read_text(encoding="utf-8")))
    rec = Recommandeur(charger_referentiel(RACINE_BACKEND / "domain_model"), banque, cfg_rec, regle=D_E)
    assert rec.regle is D_E


@pytest.mark.parametrize("n,d,e", [(0, 2, 5), (3, 0, 5), (3, 2, 0)])
def test_parametres_invalides(n, d, e):
    with pytest.raises(ValueError):
        RegleReussitesEspacees(n, d, e)
