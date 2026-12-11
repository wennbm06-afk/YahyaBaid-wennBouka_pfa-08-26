"""R7 : chaque exercice de l'échantillon est complet et sa solution de référence passe ses tests.
R11 : l'exécution isolée détecte échec, erreur et boucle infinie."""
from pathlib import Path

import yaml

from pfa08.domain_model.graph import charger_referentiel
from pfa08.domain_model.sandbox import executer

RACINE = Path(__file__).resolve().parents[1]
BANQUE = yaml.safe_load((RACINE / "domain_model/exercises/echantillon_v0.yaml").read_text(encoding="utf-8"))["exercices"]
REF = charger_referentiel(RACINE / "domain_model")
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
