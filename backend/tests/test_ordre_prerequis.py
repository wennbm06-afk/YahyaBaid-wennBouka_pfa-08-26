"""Tests des ordres de prérequis du mode objectif (tuteur/ordre_prerequis.py) — S8, étape C2, 18/12/2026.

  * p2_historique reproduit exactement l'ordre d'avant C2 (score décroissant, puis identifiant) ;
  * direct_simple : directs avant ancêtres, puis identifiant, sans regarder le score ;
  * candidat_s7q3 : direct par arc obligatoire validé, puis autres directs, puis ancêtres ; score P2 pour
    départager ; signalement si aucun arc obligatoire validé n'entre dans l'objectif ;
  * mode inconnu refusé ; démonstrateur toujours sur p2_historique ; comparaison déterministe sur de petits états.
"""
from dataclasses import dataclass

import networkx as nx
import pytest
import yaml

from pfa08.chemins import RACINE_BACKEND
from pfa08.domain_model.graph import Referentiel
from pfa08.tuteur.ordre_prerequis import SIGNALEMENT_SANS_ARC_VALIDE, VERSIONS, ordonner


@dataclass(frozen=True)
class P:
    competence: str
    score: float
    direct: bool


def _ref(statut_c01: str) -> Referentiel:
    g = nx.DiGraph()
    g.add_edge("C01", "C09", type="obligatoire", statut=statut_c01)
    g.add_edge("C07", "C09", type="recommandee", statut="propose")
    g.add_edge("C03", "C07", type="obligatoire", statut="propose")
    return Referentiel({}, [], g)


PROPOSES = [P("C01", 0.2, True), P("C07", 0.9, True), P("C03", 0.95, False)]


def test_p2_historique_score_puis_identifiant():
    liste, version, signal = ordonner(PROPOSES + [P("C02", 0.9, False)], "p2_historique", _ref("propose"), "C09")
    assert [p.competence for p in liste] == ["C03", "C02", "C07", "C01"]
    assert (version, signal) == (VERSIONS["p2_historique"], None)


def test_direct_simple_ignore_le_score():
    liste, _, signal = ordonner(PROPOSES, "direct_simple", _ref("propose"), "C09")
    assert [p.competence for p in liste] == ["C01", "C07", "C03"] and signal is None


def test_candidat_avec_arc_valide():
    liste, version, signal = ordonner(PROPOSES, "candidat_s7q3", _ref("valide"), "C09")
    assert [p.competence for p in liste] == ["C01", "C07", "C03"]
    assert version == VERSIONS["candidat_s7q3"] and signal is None


def test_candidat_sans_arc_valide_est_signale():
    liste, _, signal = ordonner(PROPOSES, "candidat_s7q3", _ref("propose"), "C09")
    assert [p.competence for p in liste] == ["C07", "C01", "C03"]       # directs par score P2, puis ancêtres
    assert signal == SIGNALEMENT_SANS_ARC_VALIDE


def test_mode_inconnu_refuse():
    with pytest.raises(ValueError):
        ordonner(PROPOSES, "autre", _ref("propose"), "C09")


def test_demonstrateur_reste_sur_l_ordre_historique():
    from pfa08.api.stockage import StockageMemoire
    from pfa08.tuteur.service import charger_tuteur
    assert charger_tuteur(StockageMemoire()).parametres_objectif.ordre_prerequis == "p2_historique"


def test_comparaison_deterministe_sur_peu_d_etats():
    import copy
    from pfa08.domain_model.graph import charger_referentiel
    from pfa08.recommendation.politiques import Exercice, Recommandeur
    from pfa08.tuteur.banque import charger_banque_demonstrateur
    from pfa08.tuteur.comparaison_ordres import comparer, resumer
    from pfa08.tuteur.objectif import ParametresObjectif
    lire = lambda c: yaml.safe_load((RACINE_BACKEND / c).read_text(encoding="utf-8"))    # noqa: E731
    cfg = copy.deepcopy(lire("configs/comparaison_c2.yaml"))
    cfg["etats"]["par_profil"] = 1
    cfg["etats"]["graines"]["base"] = 900000                     # hors plan : ne dévoile rien de la comparaison
    conf, ref = lire("configs/recommandation.yaml"), charger_referentiel(RACINE_BACKEND / "domain_model")
    rec = Recommandeur(ref, [Exercice(e["id"], e["competence"], e["difficulte"]) for e in charger_banque_demonstrateur()], conf)
    par = ParametresObjectif(("obligatoire", "recommandee"), 3, "p2_historique")
    a, b = comparer(rec, ref, conf, cfg, par), comparer(rec, ref, conf, cfg, par)
    assert a.equals(b) and len(a) == 3 * len(ref.noyau) * 3
    ref_seule = a[(a.ordre == "p2_historique") & (a.proposables > 0)]
    assert ref_seule.accord_premier.all() and ref_seule.accord_k_premiers.all()
    assert a[a.ordre == "candidat_s7q3"].signale.all()           # aucun arc validé dans le graphe livré
    assert set(resumer(a, cfg["mesures"])["tous"]) == set(cfg["ordres"])
