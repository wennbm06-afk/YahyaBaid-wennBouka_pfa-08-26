"""R7 : chaque exercice de la banque du démonstrateur est complet et sa solution de référence passe ses tests.
R11 : l'exécution isolée détecte échec, erreur et boucle infinie.
Depuis le 13/12/2026, la banque est la réunion de echantillon_v0.yaml et banque_v1.yaml (tuteur/banque.py) :
mêmes contrôles pour tous les exercices, plus la couverture du noyau et le refus d'une réponse vide."""
import ast
from collections import Counter

import pytest

from pfa08.chemins import RACINE_BACKEND
from pfa08.domain_model.graph import charger_referentiel
from rejeu_incident import executer_stable as executer   # relance après un incident technique du poste
from pfa08.tuteur.banque import BanqueIncoherente, charger_banque, charger_banque_demonstrateur

BANQUE = charger_banque_demonstrateur()
REF = charger_referentiel(RACINE_BACKEND / "domain_model")
CHAMPS = {"id", "competence", "prerequis_mobilises", "difficulte", "type", "enonce", "solution", "tests", "aides", "statut"}


def test_champs_et_identifiants():
    ids = [e["id"] for e in BANQUE]
    assert len(ids) == len(set(ids))
    for e in BANQUE:
        assert CHAMPS <= set(e), e["id"]
        assert e["competence"] in REF.noyau
        assert set(e["prerequis_mobilises"]) <= set(REF.competences)
        assert e["difficulte"] in (1, 2, 3)


def test_solutions_de_reference_passent():
    for e in BANQUE:
        r = executer(e["solution"], e["tests"])
        assert r.reussi, f"{e['id']} : {r.statut} {r.sortie}"


def test_mauvaise_solution_detectee():
    r = executer("def signe(n):\n    return 'positif'", BANQUE[0]["tests"])
    assert r.statut == "echec_test"


def test_boucle_infinie_interrompue():
    r = executer("while True:\n    pass", "", timeout_s=2)
    assert r.statut == "timeout" or (not r.reussi)


def test_erreur_syntaxe():
    assert executer("def f(:\n  pass", "").statut == "erreur"


def test_noyau_couvert_une_fois_par_difficulte():
    # 3 exercices par compétence du noyau, un par difficulté : P2 vise une difficulté selon la maîtrise.
    couverture = Counter((e["competence"], e["difficulte"]) for e in BANQUE)
    assert {(c, d) for c in REF.noyau for d in (1, 2, 3)} == set(couverture)
    assert set(couverture.values()) == {1}


def _bouchon(solution: str) -> str:
    """Réponse bâclée : les fonctions de la solution, mais qui ne font que renvoyer None (« pass » si aucune)."""
    noms = [n.name for n in ast.parse(solution).body if isinstance(n, ast.FunctionDef)]
    return "\n".join(f"def {n}(*a, **k):\n    return None" for n in noms) or "pass"


@pytest.mark.parametrize("exercice", BANQUE, ids=lambda e: e["id"])
def test_reponse_vide_refusee(exercice):
    # Des tests qui accepteraient une réponse vide ne mesureraient rien.
    assert not executer(_bouchon(exercice["solution"]), exercice["tests"]).reussi


def test_banque_refuse_un_identifiant_en_double(tmp_path, monkeypatch):
    import pfa08.tuteur.banque as banque
    (tmp_path / "a.yaml").write_text('version: "x"\nexercices:\n  - {id: EX-1}\n', encoding="utf-8")
    monkeypatch.setattr(banque, "RACINE_BACKEND", tmp_path)
    with pytest.raises(BanqueIncoherente):
        charger_banque(["a.yaml", "a.yaml"])


def test_chaque_exercice_garde_la_version_de_son_fichier():
    versions = {e["id"]: e["version_banque"] for e in BANQUE}
    assert versions["EX-C05-01"] == "0" and versions["EX-C01-01"] == "1"
