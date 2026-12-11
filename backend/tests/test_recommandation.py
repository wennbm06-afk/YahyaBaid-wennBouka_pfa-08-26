"""Tests des politiques de recommandation (P0, P1, P2 ; R0-R2 en S5), des scénarios et du simulateur (S5, S6)."""
import random

import numpy as np
import pytest
import yaml

from pfa08.chemins import RACINE_BACKEND
from pfa08.domain_model.graph import charger_referentiel
from pfa08.knowledge_tracing.bkt import ParametresBKT, trace_sequence
from pfa08.knowledge_tracing.etat import mettre_a_jour
from pfa08.knowledge_tracing.regle_maitrise import RegleMaitrise
from pfa08.recommendation.politiques import NOMS_S5, POLITIQUES, Contexte, Recommandeur, banque_controle
from pfa08.recommendation.scenarios import contexte, verifier
from pfa08.recommendation.simulation import profil_initial, simuler, simuler_oracle

REF = charger_referentiel(RACINE_BACKEND / "domain_model")
CFG = yaml.safe_load((RACINE_BACKEND / "configs/recommandation.yaml").read_text(encoding="utf-8"))
SCN = yaml.safe_load((RACINE_BACKEND / "domain_model/scenarios_recommandation.yaml").read_text(encoding="utf-8"))
BANQUE = banque_controle(yaml.safe_load((RACINE_BACKEND / "domain_model/exercises/banque_controle.yaml").read_text(encoding="utf-8")))
REC = Recommandeur(REF, BANQUE, CFG)


def ctx(base=0.2, mode="livre", **m):
    d = {c: base for c in REF.competences}
    d.update(m)
    return Contexte(d, [], mode)


def test_banque_controle_couvre_le_noyau():
    assert {e.competence for e in BANQUE} == REF.noyau and len(BANQUE) == 45


def test_jamais_hors_noyau_ni_maitrise():
    c = ctx(base=0.97, C10=0.1, C14=0.1, C11=0.4)
    assert REC.competences_candidates(c) == ["C11"]


def test_mode_strict_bloque_mode_livre_non():
    assert REC.competences_candidates(ctx(mode="strict")) == ["C01"]
    assert len(REC.competences_candidates(ctx(mode="livre"))) == 15      # aucun arc validé : rien ne bloque


def test_dernier_exercice_jamais_repropose():
    c = ctx(mode="strict")
    c.historique = [("SYN-C01-1", False)]
    for pol in POLITIQUES:
        for g in range(20):
            assert REC.recommander(c, pol, random.Random(g)).exercice.id != "SYN-C01-1"


def test_noyau_maitrise_statut_termine():
    for pol in POLITIQUES:
        assert REC.recommander(ctx(base=0.97), pol).statut == "termine"


def test_justification_complete():
    r = REC.recommander(ctx(mode="strict", C01=0.97, C02=0.97, C03=0.97, C04=0.97, C05=0.97), "P2")
    j = r.justification
    assert {"competence", "maitrise", "prerequis", "difficulte_cible", "besoin", "preparation", "diversite", "score"} <= set(j)
    assert j["score"] == pytest.approx(j["besoin"] * j["preparation"] * j["diversite"], abs=1e-3)


def test_p0_reproductible_a_graine_fixe():
    a = [REC.recommander(ctx(), "P0", random.Random(5)).exercice.id for _ in range(3)]
    assert len(set(a)) == 1


@pytest.mark.parametrize("politique,attendu", [("P2", 10), ("P1", 8)])
def test_conformite_aux_scenarios(politique, attendu):
    ok = sum(not verifier(REC.recommander(contexte(s, REF), politique), contexte(s, REF), s, REF, SCN["seuil_maitrise"])
             for s in SCN["scenarios"])
    assert ok == attendu


def test_mise_a_jour_pas_a_pas_identique_a_bkt():
    p = ParametresBKT(0.3, 0.1, 0.2, 0.1)
    ref = trace_sequence(np.array([1, 0, 1]), p)
    L = p.L0
    for t, c in enumerate([1, 0, 1]):
        u = mettre_a_jour(L, bool(c), p)
        assert u.p_predite == pytest.approx(ref["p"][t]) and u.l_posterior == pytest.approx(ref["posterior"][t])
        L = u.l_prior_suivant


def test_simulateur_valide_par_l_oracle():
    theta0 = profil_initial("debutant", REF, random.Random(0))
    r = simuler_oracle(REF, theta0, 400, 0)
    assert r.maitrisees_fin == 15 and r.pas_noyau_maitrise is not None


def test_simulation_appariee_et_deterministe():
    theta0 = profil_initial("lacunaire", REF, random.Random(3))
    bkt = ParametresBKT(**CFG["bkt_apriori"])
    a = simuler(REC, REF, theta0, "P2", "livre", 50, 3, bkt)
    b = simuler(REC, REF, theta0, "P2", "livre", 50, 3, bkt)
    assert a == b


# ---------- S6 : renommage R0/R1/R2 -> P0/P1/P2 (journal du 03/12/2026)
def test_correspondance_s5_complete_et_bijective():
    # Chaque ancien nom a exactement un nouveau nom, et tous les nouveaux noms sont couverts.
    assert set(NOMS_S5) == {"R0", "R1", "R2"} and sorted(NOMS_S5.values()) == list(POLITIQUES) == ["P0", "P1", "P2"]


@pytest.mark.parametrize("ancien", ["R0", "R1", "R2", "inconnue"])
def test_anciens_noms_refuses_par_le_backend(ancien):
    # Refus même quand le noyau est maîtrisé : le nom est contrôlé avant tout calcul.
    for base in (0.2, 0.97):
        with pytest.raises(ValueError, match="politique inconnue"):
            REC.recommander(ctx(base=base), ancien)


# ---------- S6 : correctif (a), règle de preuve branchée dans le recommandeur (protocole S6 §3.1)
REGLE_A = RegleMaitrise.depuis_config(CFG["seuil_maitrise"], {"difficulte_min": 2, "reussites_min": 1})
REC_A = Recommandeur(REF, BANQUE, CFG, REGLE_A)


def ctx_preuves(mode, preuves, base=0.2, **m):
    """Contexte dont l'historique contient une réussite à SYN-<c>-2 pour chaque compétence de `preuves`."""
    c = ctx(base=base, mode=mode, **m)
    c.historique = [(f"SYN-{k}-2", True) for k in sorted(preuves)]
    return c


def test_regle_par_defaut_identique_a_s5():
    assert REC.regle == RegleMaitrise(CFG["seuil_maitrise"]) and REC.regle.preuve is None


def test_seuil_de_la_regle_coherent_avec_la_config():
    with pytest.raises(ValueError):
        Recommandeur(REF, BANQUE, CFG, RegleMaitrise(0.9))


def test_preuve_manquante_garde_la_competence_candidate():
    c = ctx_preuves("livre", [], base=0.2, C13=0.98)
    assert "C13" not in REC.competences_candidates(c)        # règle de S5 : 0,98 >= 0,95, donc écartée
    assert "C13" in REC_A.competences_candidates(c)          # (a) : jamais réussie à difficulté >= 2


def test_prerequis_sans_preuve_bloque_en_mode_strict():
    base = {k: 0.97 for k in ("C01", "C02", "C03", "C05")}
    c = ctx_preuves("strict", ["C01", "C02", "C03", "C05"], base=0.2, C12=0.97, **base)
    assert "C13" in REC.competences_candidates(c)            # S5 : C12 compte comme acquise
    assert "C13" not in REC_A.competences_candidates(c)      # (a) : C12 sans preuve bloque C13 (arc obligatoire)
    c.historique.append(("SYN-C12-3", True))
    assert "C13" in REC_A.competences_candidates(c)          # une réussite à difficulté 3 lève le blocage


def test_statut_termine_seulement_avec_toutes_les_preuves():
    sans = sorted(REF.noyau - {"C06"})
    for pol in POLITIQUES:
        assert REC.recommander(ctx_preuves("livre", sans, base=0.97), pol).statut == "termine"
        r = REC_A.recommander(ctx_preuves("livre", sans, base=0.97), pol, random.Random(0))
        assert r.statut == "ok" and r.exercice.competence == "C06"
        assert REC_A.recommander(ctx_preuves("livre", REF.noyau, base=0.97), pol).statut == "termine"


def test_regle_a_ne_declare_jamais_plus_que_s5_sur_un_meme_contexte():
    rng = random.Random(3)
    for _ in range(50):
        c = ctx(base=0.5, **{k: rng.choice([0.5, 0.96, 0.99]) for k in REF.competences})
        c.historique = [(rng.choice(BANQUE).id, rng.random() < 0.5) for _ in range(rng.randint(0, 30))]
        assert REC_A.maitrisees(c) <= REC.maitrisees(c)


def test_simulation_avec_regle_a_deterministe():
    # Les trajectoires diffèrent de S5 (autres recommandations) : on ne vérifie ici que le déterminisme.
    theta0 = profil_initial("intermediaire", REF, random.Random(11))
    bkt = ParametresBKT(**CFG["bkt_apriori"])
    a = simuler(REC_A, REF, theta0, "P2", "livre", 60, 11, bkt)
    assert a == simuler(REC_A, REF, theta0, "P2", "livre", 60, 11, bkt) and 0 <= a.faux_maitrises_fin <= 15


# ---------- S6 : correctif (b), L0 du suivi utilisé pour les compétences jamais observées
def test_l0_du_suivi_pour_une_competence_jamais_observee():
    vide = Contexte({}, [], "livre")
    assert REC.m(vide, "C01") == CFG["bkt_apriori"]["L0"]                     # défaut : S5
    rec_b = Recommandeur(REF, BANQUE, CFG, apriori=ParametresBKT(0.1, 0.05, 0.3, 0.1))
    assert rec_b.m(vide, "C01") == 0.1
    assert rec_b.m(Contexte({"C01": 0.4}, [], "livre"), "C01") == 0.4         # une valeur observée prime
