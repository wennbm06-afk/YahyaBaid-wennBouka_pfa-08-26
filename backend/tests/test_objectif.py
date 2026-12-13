"""Tests de l'objectif choisi par l'apprenant (tuteur/objectif.py, route ?objectif=, journal du 13/12/2026).

Vérifie : chemin vers l'objectif (types d'arcs configurés), exercice toujours pris dans l'objectif avec le score
P2 inchangé, prérequis proposés (non maîtrisés, triés par score P2, nombre borné, drapeau direct), objectif
atteint, erreurs 404/422, enregistrement marqué "objectif", et réponse sans objectif identique à S5.
"""
import pytest
import yaml

from pfa08.api.stockage import StockageMemoire
from pfa08.chemins import RACINE_BACKEND
from pfa08.domain_model.graph import charger_referentiel
from pfa08.recommendation.politiques import Contexte
from pfa08.tuteur.objectif import ObjectifHorsNoyau, chemin_vers, recommander_vers_objectif
from pfa08.tuteur.service import CompetenceInconnue, charger_tuteur

REF = charger_referentiel(RACINE_BACKEND / "domain_model")
CONFIG = yaml.safe_load((RACINE_BACKEND / "configs/demonstrateur.yaml").read_text(encoding="utf-8"))
TYPES = tuple(CONFIG["objectif"]["types_arcs_chemin"])
N_MAX = CONFIG["objectif"]["nb_prerequis_proposes"]


class StockageEspion(StockageMemoire):
    """Stockage en mémoire qui garde les recommandations enregistrées (le vrai n'en garde aucune)."""

    def __init__(self) -> None:
        super().__init__()
        self.enregistrees: list[tuple] = []

    def enregistrer_recommandation(self, apprenant, exercice_id, politique, score, justification) -> None:
        self.enregistrees.append((apprenant, exercice_id, politique, score, justification))


def _contexte(tuteur, **maitrise: float) -> Contexte:
    base = {c: tuteur.parametres.L0 for c in REF.competences} | maitrise
    return Contexte(base, [], tuteur.configuration["mode_graphe_demonstrateur"])


def _vers(tuteur, contexte: Contexte, objectif: str, politique: str = "P2"):
    return recommander_vers_objectif(tuteur.recommandeur, REF, tuteur.configuration, contexte, objectif, politique,
                                     tuteur.parametres_objectif)


def test_configuration_exclut_l_approfondissement():
    assert set(TYPES) == {"obligatoire", "recommandee"} and N_MAX == 3


def test_chemin_suit_seulement_les_types_demandes():
    assert chemin_vers(REF, "C01", TYPES) == set()
    assert chemin_vers(REF, "C05", TYPES) == {"C01", "C02", "C03"}
    # C09 -> C19 est un arc d'approfondissement : C09 n'est sur le chemin que si ce type est suivi.
    assert "C09" not in chemin_vers(REF, "C19", TYPES)
    assert "C09" in chemin_vers(REF, "C19", TYPES + ("approfondissement",))


@pytest.mark.parametrize("objectif", sorted(REF.noyau))
def test_exercice_toujours_de_l_objectif(objectif):
    tuteur = charger_tuteur(StockageMemoire())
    res = _vers(tuteur, _contexte(tuteur), objectif)
    assert res.recommandation.statut == "ok" and res.recommandation.exercice.competence == objectif
    assert res.recommandation.justification["competence"] == objectif and not res.atteint


def test_score_de_l_objectif_est_celui_de_p2():
    tuteur = charger_tuteur(StockageMemoire())
    ctx = _contexte(tuteur)
    res = _vers(tuteur, ctx, "C05")
    rec = tuteur.recommandeur
    attendu = (1 - rec.m(ctx, "C05")) * rec.preparation(ctx, "C05") * rec.diversite(ctx, "C05")
    assert res.recommandation.score == pytest.approx(attendu)


def test_prerequis_proposes_tries_bornes_et_non_maitrises():
    tuteur = charger_tuteur(StockageMemoire())
    res = _vers(tuteur, _contexte(tuteur, C01=0.97), "C19")
    proposes = res.prerequis_proposes
    assert 0 < len(proposes) <= N_MAX
    assert all(p.competence in chemin_vers(REF, "C19", TYPES) and p.competence != "C01" for p in proposes)
    assert [p.score for p in proposes] == sorted((p.score for p in proposes), reverse=True)
    directs = {s for s, _, d in REF.graphe.in_edges("C19", data=True) if d["type"] in TYPES}
    assert all(p.direct == (p.competence in directs) for p in proposes)
    assert all(tuteur.exercices[p.exercice_id]["competence"] == p.competence for p in proposes)


def test_prerequis_maitrises_plus_proposes():
    tuteur = charger_tuteur(StockageMemoire())
    res = _vers(tuteur, _contexte(tuteur, C01=0.97, C02=0.97, C03=0.97), "C05")
    assert res.prerequis_proposes == [] and res.recommandation.exercice.competence == "C05"


def test_objectif_atteint():
    tuteur = charger_tuteur(StockageMemoire())
    res = _vers(tuteur, _contexte(tuteur, C05=0.97), "C05")
    assert res.atteint and res.recommandation.exercice is None
    assert {p.competence for p in res.prerequis_proposes} == {"C01", "C02", "C03"}


def test_objectif_hors_noyau_ou_inconnu():
    tuteur = charger_tuteur(StockageMemoire())
    with pytest.raises(ObjectifHorsNoyau):
        tuteur.recommander_objectif("a", "C10", "P2")
    with pytest.raises(CompetenceInconnue):
        tuteur.recommander_objectif("a", "C99", "P2")


def test_enregistrement_marque_l_objectif_et_apercu_n_enregistre_rien():
    stockage = StockageEspion()
    tuteur = charger_tuteur(stockage)
    tuteur.recommander_objectif("a", "C05", "P2", enregistrer=False)
    assert stockage.enregistrees == []
    res = tuteur.recommander_objectif("a", "C05", "P2")
    (_, exercice_id, politique, _, justification), = stockage.enregistrees
    assert exercice_id == res.recommandation.exercice.id and politique == "P2" and justification["objectif"] == "C05"


# ---------- API
httpx = pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from pfa08.api.app import creer_app  # noqa: E402

client = TestClient(creer_app(StockageMemoire()))


@pytest.mark.parametrize("chemin", ["/recommandations/obj-a", "/recommandations/obj-a/apercu"])
def test_route_avec_objectif(chemin):
    r = client.get(chemin, params={"objectif": "C05"})
    assert r.status_code == 200
    d = r.json()
    assert d["statut"] == "ok" and d["objectif"] == "C05" and d["exercice_id"].startswith("EX-C05-")
    assert [p["competence"] for p in d["prerequis_proposes"]] == ["C01", "C02", "C03"]
    assert set(d["prerequis_proposes"][0]) == {"competence", "maitrise", "exercice_id", "score", "direct"}


def test_route_sans_objectif_inchangee():
    d = client.get("/recommandations/obj-b/apercu").json()
    assert d["objectif"] is None and d["prerequis_proposes"] == []
    assert d["statut"] == "ok"


@pytest.mark.parametrize("objectif, code", [("C99", 404), ("C10", 422)])
def test_route_objectif_refuse(objectif, code):
    assert client.get("/recommandations/obj-c", params={"objectif": objectif}).status_code == code
    assert client.get("/recommandations/obj-c/apercu", params={"objectif": objectif}).status_code == code
