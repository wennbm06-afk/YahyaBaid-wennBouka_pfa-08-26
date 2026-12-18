"""Tests du correctif (a) branché dans le tuteur, sans base (S8, étape B4, 17/12/2026).

Le correctif (a) de S6 (knowledge_tracing/regle_maitrise.py, protocole S6 §3.1) exige, en plus du seuil, au moins
une réussite à un exercice de difficulté >= 2 sur la compétence. L'encadrant le garde comme garde-fou configurable
(expertise S6, Q1) et demande de tester :
  * l'état importé : probabilité élevée sans preuve dans l'historique, ou historique hors banque ;
  * le repli de difficulté : exercice visé absent, banque sans exercice assez difficile ;
  * la persistance de la preuve : relue par un nouveau tuteur, sans compter les incidents ni les rejeux ;
  * le changement de politique : la décision ne dépend que de l'état, pas de la politique (P0, P1, P2, objectif) ;
    activer ou retirer la règle sur un état existant ne modifie rien de stocké.
La migration et le redémarrage réel (PostgreSQL) sont dans test_persistance_b4.py.
Paramètres de la règle : ceux de K_a, lus dans configs/evaluation_s6.yaml (scellé, lu seulement).
"""
import uuid

import pytest
import yaml

from pfa08.api.stockage import StockageMemoire
from pfa08.chemins import RACINE_BACKEND
from pfa08.domain_model.sandbox import VERSION_CORRECTEUR
from pfa08.knowledge_tracing.regle_maitrise import PreuveDifficile, RegleMaitrise
from pfa08.tuteur.service import Tuteur, charger_tuteur

_EVAL_S6 = yaml.safe_load((RACINE_BACKEND / "configs/evaluation_s6.yaml").read_text(encoding="utf-8"))
REGLE_A = RegleMaitrise.depuis_config(_EVAL_S6["seuil_maitrise"], _EVAL_S6["configurations"]["K_a"]["preuve_difficile"])
D_MIN = REGLE_A.preuve.difficulte_min
HAUTE = 0.99                      # probabilité importée, au-dessus du seuil de 0,95
POLITIQUES = ("P0", "P1", "P2")


def _importer(stockage: StockageMemoire, apprenant: str, maitrise: dict[str, float],
              historique: list[tuple[str, bool]] = ()) -> None:
    """Simule un état importé (aucune route ne le fait : un import passerait par un script).

    Écrit directement les probabilités et l'historique du stockage en mémoire, sans correction ni version.
    """
    for c, p in maitrise.items():
        stockage._prior[(apprenant, c)] = p
    stockage._historique.setdefault(apprenant, []).extend(historique)


def _soumettre_solution(tuteur: Tuteur, apprenant: str, exercice_id: str, requete_id: uuid.UUID | None = None,
                        essais: int = 3):
    """Soumet la solution de référence ; sur incident technique (poste saturé), rejoue la MÊME requête avec le
    même code, comme le prévoit B2 (rejeu contrôlé) : un incident ne touche pas l'état, la preuve reste exacte."""
    requete_id = requete_id or uuid.uuid4()
    for _ in range(essais):
        e = tuteur.soumettre(apprenant, exercice_id, tuteur.exercices[exercice_id]["solution"], requete_id)
        if getattr(e, "verdict", None) != "incident_technique":
            break
    assert getattr(e, "correct", None) is True, e
    return e


def _difficile(tuteur: Tuteur, competence: str) -> str:
    """Un exercice de la compétence de difficulté >= D_MIN (le plus facile de ceux-là)."""
    return min((e["difficulte"], e["id"]) for e in tuteur.exercices.values()
               if e["competence"] == competence and e["difficulte"] >= D_MIN)[1]


def _facile(tuteur: Tuteur, competence: str) -> str:
    return min((e["difficulte"], e["id"]) for e in tuteur.exercices.values() if e["competence"] == competence)[1]


# ---------------------------------------------------------------- configuration

def test_demonstrateur_reste_sur_k_ref():
    from pfa08.api.app import creer_app
    assert charger_tuteur(StockageMemoire()).recommandeur.regle.preuve is None
    assert creer_app(StockageMemoire()).state.tuteur.recommandeur.regle.preuve is None


def test_regle_a_lue_dans_la_configuration_scellee():
    assert REGLE_A.preuve is not None and REGLE_A.seuil == charger_tuteur(StockageMemoire()).recommandeur.seuil


def test_banque_reelle_permet_la_preuve_partout():
    """Chaque compétence du noyau a au moins un exercice assez difficile : la règle (a) n'y bloque personne."""
    t = charger_tuteur(StockageMemoire(), REGLE_A)
    for c in t.referentiel.noyau:
        assert _difficile(t, c)


# ---------------------------------------------------------------- état importé

def test_etat_importe_sans_historique():
    s = StockageMemoire()
    _importer(s, "imp", {"C05": HAUTE})
    ref, a = charger_tuteur(s), charger_tuteur(s, REGLE_A)
    assert "C05" in ref.declarees_maitrisees("imp")
    assert "C05" not in a.declarees_maitrisees("imp")
    assert ref.etat("imp")["maitrise"] == a.etat("imp")["maitrise"] == {"C05": HAUTE}   # probabilité inchangée


@pytest.mark.parametrize("historique,attendu", [
    ([("EX-ANCIEN-C05-09", True)], False),                 # exercice hors banque : difficulté inconnue
    ([("EX-C05-01", True)], False),                        # réussite facile seulement
    ([("EX-C05-02", False), ("EX-C05-03", False)], False),  # échecs difficiles : pas des preuves
    ([("EX-C05-01", True), ("EX-C05-02", True)], True),    # une réussite à difficulté 2
    ([("EX-C05-03", True), ("EX-C05-01", False)], True),   # preuve ancienne, suivie d'un échec : comptée
])
def test_historique_importe(historique, attendu):
    s = StockageMemoire()
    _importer(s, "imp", {"C05": HAUTE}, historique)
    assert ("C05" in charger_tuteur(s, REGLE_A).declarees_maitrisees("imp")) is attendu


def test_etat_importe_reste_proposable_avec_un_exercice_probant():
    s = StockageMemoire()
    _importer(s, "imp", {"C05": HAUTE}, [("EX-C05-01", True)])
    ref, a = charger_tuteur(s), charger_tuteur(s, REGLE_A)
    assert "C05" not in ref.recommandeur.competences_candidates(ref._contexte("imp"))
    assert "C05" in a.recommandeur.competences_candidates(a._contexte("imp"))
    assert a.recommandeur.choisir_exercice(a._contexte("imp"), "C05").difficulte >= D_MIN


# ---------------------------------------------------------------- repli de difficulté

def test_repli_quand_l_exercice_vise_vient_d_etre_fait():
    """Difficulté visée 3 exclue (dernier exercice) : repli sur la difficulté 2, qui compte encore comme preuve."""
    s = StockageMemoire()
    _importer(s, "rep", {"C05": HAUTE}, [("EX-C05-03", False)])
    t = charger_tuteur(s, REGLE_A)
    choix = t.recommandeur.choisir_exercice(t._contexte("rep"), "C05")
    assert (choix.id, choix.difficulte) == ("EX-C05-02", 2)
    _soumettre_solution(t, "rep", choix.id)
    assert "C05" in t.declarees_maitrisees("rep")


def test_banque_sans_exercice_difficile_limite_documentee():
    """Limite du garde-fou : si la banque n'a aucun exercice de difficulté >= 2 pour une compétence, la règle (a)
    ne la déclare jamais maîtrisée ; le tuteur se replie sur l'exercice facile et ne conclut pas (« termine »)."""
    base = charger_tuteur(StockageMemoire())
    exercices = {k: v for k, v in base.exercices.items()
                 if v["competence"] != "C05" or v["difficulte"] < D_MIN}
    s = StockageMemoire()
    tout = {c: HAUTE for c in base.referentiel.competences}
    preuves = [(_difficile(base, c), True) for c in sorted(base.referentiel.noyau) if c != "C05"]
    # Dernier exercice pris hors de C05, pour que l'exercice facile de C05 ne soit pas exclu comme « dernier ».
    _importer(s, "rep", tout, [(_facile(base, "C05"), True)] * 3 + preuves)

    def tuteur(regle):
        return Tuteur(s, base.configuration, exercices, base.referentiel, base.limites, base.parametres_objectif, regle)

    assert tuteur(None).recommander("rep", "P1", enregistrer=False).statut == "termine"
    rec = tuteur(REGLE_A).recommander("rep", "P1", enregistrer=False)
    assert (rec.statut, rec.exercice.id) == ("ok", _facile(base, "C05"))
    assert "C05" not in tuteur(REGLE_A).declarees_maitrisees("rep")


# ---------------------------------------------------------------- persistance de la preuve

def test_preuve_relue_par_un_nouveau_tuteur():
    s = StockageMemoire()
    t = charger_tuteur(s, REGLE_A)
    for ex in ("EX-C05-01", "EX-C05-02", "EX-C05-03"):
        _soumettre_solution(t, "per", ex)
    assert "C05" in t.declarees_maitrisees("per")
    assert charger_tuteur(s, REGLE_A).declarees_maitrisees("per") == t.declarees_maitrisees("per")


def test_incident_ne_compte_pas_comme_preuve():
    s = StockageMemoire()
    _importer(s, "inc", {"C05": HAUTE})
    s.enregistrer_incident("inc", "EX-C05-02", "C05", uuid.uuid4(), "...", "incident_technique",
                           "interpréteur trop lent", VERSION_CORRECTEUR)
    assert "C05" not in charger_tuteur(s, REGLE_A).declarees_maitrisees("inc")


def test_rejeu_ne_double_pas_la_preuve():
    """Avec deux preuves exigées (valeur de test), la même requête envoyée deux fois n'en compte qu'une."""
    deux = RegleMaitrise(REGLE_A.seuil, PreuveDifficile(D_MIN, 2))
    s = StockageMemoire()
    _importer(s, "rej", {"C05": HAUTE})
    t = charger_tuteur(s, deux)
    rid = uuid.uuid4()
    _soumettre_solution(t, "rej", "EX-C05-02", rid)
    assert t.soumettre("rej", "EX-C05-02", "ignoré : requête déjà comptée", rid).rejoue
    assert "C05" not in t.declarees_maitrisees("rej")
    _soumettre_solution(t, "rej", "EX-C05-03")
    assert "C05" in t.declarees_maitrisees("rej")


# ---------------------------------------------------------------- changement de politique

def _etat_mixte() -> StockageMemoire:
    """C05 et C06 au-dessus du seuil ; seule C05 a une preuve difficile."""
    s = StockageMemoire()
    _importer(s, "mix", {"C05": HAUTE, "C06": HAUTE}, [("EX-C05-02", True), ("EX-C06-01", True)])
    return s


def test_decision_independante_de_la_politique():
    s = _etat_mixte()
    t = charger_tuteur(s, REGLE_A)
    avant = t.declarees_maitrisees("mix")
    assert "C05" in avant and "C06" not in avant
    for politique in POLITIQUES:
        rec = t.recommander("mix", politique, enregistrer=False)
        assert rec.exercice is not None and rec.exercice.competence not in avant
        t.recommander_objectif("mix", "C07", politique, enregistrer=False)
        assert t.declarees_maitrisees("mix") == avant


def test_preuve_gardee_quand_la_politique_change():
    """Parcours réel (bac à sable) en alternant les politiques : chaque compétence déclarée a toujours sa preuve."""
    s = StockageMemoire()
    t = charger_tuteur(s, REGLE_A)
    for i in range(9):
        rec = t.recommander("alt", POLITIQUES[i % 3])
        assert rec.statut == "ok"
        _soumettre_solution(t, "alt", rec.exercice.id)
        maitrise, historique = t.stockage.maitrises("alt"), t.stockage.historique("alt")
        for c in t.declarees_maitrisees("alt"):
            assert maitrise[c] >= REGLE_A.seuil
            assert any(ok and t.exercices[ex]["competence"] == c and t.exercices[ex]["difficulte"] >= D_MIN
                       for ex, ok in historique)
    assert t.declarees_maitrisees("alt"), "le parcours doit déclarer au moins une compétence"


def test_activer_puis_retirer_la_regle_ne_modifie_rien_de_stocke():
    s = _etat_mixte()
    instantane = (dict(s._prior), {k: list(v) for k, v in s._historique.items()})
    assert charger_tuteur(s).declarees_maitrisees("mix") == ["C05", "C06"]
    assert charger_tuteur(s, REGLE_A).declarees_maitrisees("mix") == ["C05"]
    assert charger_tuteur(s).declarees_maitrisees("mix") == ["C05", "C06"]
    assert (dict(s._prior), {k: list(v) for k, v in s._historique.items()}) == instantane
