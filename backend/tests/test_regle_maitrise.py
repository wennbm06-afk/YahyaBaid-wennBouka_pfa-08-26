"""Tests de la règle de maîtrise (knowledge_tracing/regle_maitrise.py) — S6, correctif (a).

Situations synthétiques, distinctes des scénarios scellés SC01-SC10 (qui ne sont évalués qu'à l'étape 4).
"""
import pytest

from pfa08.knowledge_tracing.regle_maitrise import PreuveDifficile, RegleMaitrise

META = {"X-1": ("A", 1), "X-2": ("A", 2), "X-3": ("A", 3), "Y-2": ("B", 2)}
S5 = RegleMaitrise(0.95)
A = RegleMaitrise(0.95, PreuveDifficile(difficulte_min=2, reussites_min=1))


def test_sans_preuve_regle_de_s5_seuil_seul():
    assert S5.maitrisees({"A": 0.95, "B": 0.9499}, [], META) == {"A"}     # seuil inclus, comme en S5 (>=)


def test_avec_preuve_le_seuil_ne_suffit_plus():
    assert A.maitrisees({"A": 0.99}, [], META) == set()


@pytest.mark.parametrize("historique,attendu", [
    ([("X-1", True)] * 5, set()),                 # réussites faciles seulement : pas de preuve
    ([("X-2", False), ("X-3", False)], set()),    # échecs difficiles : pas de preuve
    ([("X-2", True)], {"A"}),                     # difficulté 2 : preuve
    ([("X-3", True)], {"A"}),                     # difficulté 3 : preuve
    ([("Y-2", True)], set()),                     # réussite difficile sur une AUTRE compétence
    ([("INCONNU", True)], set()),                 # exercice sans métadonnées : ignoré
    ([("X-2", True), ("X-1", False), ("X-1", False)], {"A"}),   # preuve ancienne : compte (n'importe quand)
])
def test_preuve_par_competence(historique, attendu):
    assert A.maitrisees({"A": 0.97}, historique, META) == attendu


def test_preuve_sans_seuil_ne_suffit_pas():
    assert A.maitrisees({"A": 0.94}, [("X-3", True)], META) == set()


def test_nombre_minimal_de_reussites():
    r = RegleMaitrise(0.95, PreuveDifficile(difficulte_min=2, reussites_min=2))
    assert r.maitrisees({"A": 0.97}, [("X-2", True)], META) == set()
    assert r.maitrisees({"A": 0.97}, [("X-2", True), ("X-3", True)], META) == {"A"}


def test_comptage_des_preuves():
    h = [("X-2", True), ("X-3", True), ("X-1", True), ("Y-2", True), ("Y-2", False)]
    assert A.preuves(h, META) == {"A": 2, "B": 1}
    assert S5.preuves(h, META) == {}               # sans preuve exigée, rien à compter


def test_construction_depuis_la_configuration():
    assert RegleMaitrise.depuis_config(0.95, None) == S5
    assert RegleMaitrise.depuis_config(0.95, {"difficulte_min": 2, "reussites_min": 1}) == A


@pytest.mark.parametrize("seuil,d,n", [(0.0, 2, 1), (1.2, 2, 1), (0.95, 0, 1), (0.95, 2, 0)])
def test_parametres_invalides_refuses(seuil, d, n):
    with pytest.raises(ValueError):
        RegleMaitrise(seuil, PreuveDifficile(d, n))
