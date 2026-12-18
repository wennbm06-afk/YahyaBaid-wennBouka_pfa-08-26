"""Tests PostgreSQL du correctif (a) branché dans le tuteur (S8, étape B4, 17/12/2026).

  (a) persistance de la preuve après redémarrage : nouveau stockage et nouveau tuteur sur la même base, même
      décision et même recommandation ; la preuve n'est lue que dans la table interaction ;
  (b) état importé : une ligne etat_maitrise sans version (modele « import », probabilité au-dessus du seuil)
      adossée à une réussite facile n'est pas déclarée maîtrisée par la règle (a), alors qu'elle l'est sous K_ref ;
  (c) migration : une base revenue au schéma v4 (sans colonnes de version) puis migrée garde la même décision,
      le même historique, et accepte de nouvelles soumissions.
Les cas sans base (repli de difficulté, changement de politique, incidents, rejeu) sont dans test_correctif_a_b4.py.
Nécessitent PFA08_TEST_DSN (outils_postgres.py).
"""
from outils_postgres import base_neuve, pytestmark  # noqa: F401
from test_correctif_a_b4 import HAUTE, REGLE_A, _soumettre_solution

PARCOURS = ("EX-C05-01", "EX-C05-02", "EX-C05-03")     # 3 réussites dont 2 difficiles : C05 au-dessus de 0,95


def _tuteur(base, regle=REGLE_A):
    from pfa08.api.stockage import StockagePostgres
    from pfa08.tuteur.service import charger_tuteur
    return charger_tuteur(StockagePostgres(base), regle)


def _vue(tuteur, apprenant):
    """Ce que le tuteur décide pour l'apprenant : compétences déclarées et recommandations (sans rien écrire)."""
    recs = []
    for politique in ("P1", "P2"):
        r = tuteur.recommander(apprenant, politique, enregistrer=False)
        recs.append((r.statut, r.exercice.id if r.exercice else None))
    return tuteur.declarees_maitrisees(apprenant), tuteur.stockage.historique(apprenant), recs


def test_preuve_persiste_apres_redemarrage(base_neuve):
    t = _tuteur(base_neuve)
    for ex in PARCOURS:
        _soumettre_solution(t, "pg_b4_a", ex)
    avant = _vue(t, "pg_b4_a")
    assert "C05" in avant[0]
    del t                                               # « redémarrage » : plus rien en mémoire du processus
    assert _vue(_tuteur(base_neuve), "pg_b4_a") == avant


def test_etat_importe(base_neuve):
    import psycopg
    from pfa08.api.stockage import uuid_apprenant
    _soumettre_solution(_tuteur(base_neuve), "pg_b4_b", "EX-C05-01")     # réussite facile : pas une preuve
    with psycopg.connect(base_neuve) as cx:              # la ligne d'état devient un état importé, sans version
        cx.execute("""UPDATE etat_maitrise SET l_prior_suivant=%s, modele='import', requete_id=NULL, config_bkt=NULL,
                      verdict=NULL, version_correcteur=NULL WHERE apprenant_id=%s""", (HAUTE, uuid_apprenant("pg_b4_b")))
    assert "C05" in _tuteur(base_neuve, None).declarees_maitrisees("pg_b4_b")
    a = _tuteur(base_neuve)
    assert "C05" not in a.declarees_maitrisees("pg_b4_b")
    assert a.etat("pg_b4_b")["maitrise"]["C05"] == HAUTE
    _soumettre_solution(a, "pg_b4_b", "EX-C05-02")       # la preuve arrive : décision prise, sans réinitialiser
    assert "C05" in a.declarees_maitrisees("pg_b4_b")


def test_preuve_apres_migration_des_versions(base_neuve):
    import psycopg
    from pfa08.api.stockage import StockagePostgres
    t = _tuteur(base_neuve)
    for ex in PARCOURS:
        _soumettre_solution(t, "pg_b4_c", ex)
    avant = _vue(t, "pg_b4_c")
    with psycopg.connect(base_neuve) as cx:              # retour à une base v4 : colonnes de version absentes
        for col in ("requete_id", "config_bkt", "verdict", "version_correcteur"):
            cx.execute(f"ALTER TABLE etat_maitrise DROP COLUMN {col}")
    StockagePostgres(base_neuve).initialiser()
    apres = _tuteur(base_neuve)
    assert _vue(apres, "pg_b4_c") == avant
    _soumettre_solution(apres, "pg_b4_c", "EX-C06-02")
    assert apres.stockage.historique("pg_b4_c")[-1] == ("EX-C06-02", True)
