"""S5 — Grilles de relecture pédagogique (recommandation R8) : 22 arcs obligatoires, 6 exercices (v0) et,
depuis le 13/12/2026, les 39 exercices de la banque v1.

Grille de l'encadrant (expertise S4 §5.6) : nécessité du prérequis, exemple, contre-exemple, justification
didactique. Les colonnes « proposition » sont remplies par le binôme ; les colonnes « décision » restent
vides et appartiennent à l'encadrant. Priorité 1 = arc dont la cible appartient au noyau et est de niveau
1 ou 2 (il bloquerait des activités d'initiation) ; 2 = autre arc du noyau ; 3 = arc hors noyau.
Grille v1 dans un fichier à part : grille_relecture_exercices.csv est un artefact de S5 (empreinte dans
reports/rejeu/empreintes.csv) et reste identique. Pour la v1, la colonne « solution_de_reference » est établie
en exécutant chaque solution contre ses tests dans le bac à sable, et le point d'attention signale aussi les
consignes de méthode (« avec une boucle for », « sans sum() »…) que les tests ne peuvent pas vérifier.
Usage : python backend/scripts/generer_grille_relecture.py
Sortie : docs/grille_relecture_arcs.csv, docs/grille_relecture_exercices.csv, docs/grille_relecture_exercices_v1.csv
"""
import sys
from pathlib import Path

import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.domain_model.graph import charger_referentiel  # noqa: E402
from pfa08.domain_model.sandbox import executer  # noqa: E402

ref = charger_referentiel(RACINE_BACKEND / "domain_model")
EXEMPLES = {  # (source, cible): (exemple où la source est nécessaire, contre-exemple éventuel, proposition)
    ("C01", "C02"): ("Expliquer pourquoi x = '3' puis x + 1 échoue suppose de manipuler la variable x.", "type(3) ou int('3') se pratiquent sans aucune variable.", "Discutable : nécessaire pour les conversions sur des valeurs saisies, pas pour identifier un type."),
    ("C02", "C03"): ("7 / 2 donne 3.5 et 7 // 2 donne 3 : le résultat dépend du type.", "2 + 3 * 4 se calcule sans connaître la notion de type.", "Maintenir : la priorité seule n'en dépend pas, mais / et // et les erreurs de type, si."),
    ("C01", "C04"): ("nom = input() stocke la saisie dans une variable.", "print('Bonjour') ne demande aucune variable.", "Maintenir pour input ; print seul est possible avant C01."),
    ("C03", "C05"): ("if age >= 18 évalue une comparaison.", "Aucun : toute condition est une expression booléenne.", "Maintenir."),
    ("C05", "C06"): ("while n > 0 répète tant que la condition est vraie.", "Aucun.", "Maintenir."),
    ("C03", "C07"): ("total = total + i accumule une expression dans la boucle.", "for c in 'abc': print(c) n'utilise aucune expression arithmétique.", "Discutable : nécessaire pour l'accumulation et range(a, b), pas pour un parcours simple."),
    ("C02", "C08"): ("Indexer s[0] suppose de savoir que s est une chaîne.", "Aucun.", "Maintenir."),
    ("C01", "C09"): ("notes = [12, 15] puis notes.append(9) modifie une variable.", "[1, 2, 3][0] s'évalue sans variable, mais l'usage réel en exige une.", "Maintenir."),
    ("C09", "C10"): ("Définir un tuple par contraste avec une liste modifiable.", "Un tuple (1, 2) peut être présenté seul.", "Hors noyau : à arbitrer en seconde phase."),
    ("C09", "C11"): ("Accès par indice puis par clé, ajout d'éléments à une collection.", "Un dictionnaire {'a': 1} se lit sans avoir vu les listes.", "Discutable : l'ordre de cours est habituel, la dépendance conceptuelle est faible."),
    ("C05", "C12"): ("Une fonction utile contient souvent un if (valeur absolue, signe).", "def carre(x): return x * x n'a aucun branchement.", "Discutable : utile pour des exercices réalistes, pas pour définir une fonction."),
    ("C12", "C13"): ("Les valeurs par défaut prolongent la définition d'une fonction.", "Aucun.", "Maintenir."),
    ("C12", "C14"): ("La portée locale n'existe qu'à l'intérieur d'une fonction.", "Aucun.", "Hors noyau ; maintenir."),
    ("C13", "C15"): ("fact(n - 1) passe un argument modifié à chaque appel.", "Un seul paramètre suffit : les valeurs par défaut ne sont pas nécessaires.", "Hors noyau ; à requalifier en C12 -> C15."),
    ("C05", "C15"): ("Le cas de base if n == 0 est un test.", "Aucun.", "Hors noyau ; maintenir."),
    ("C05", "C16"): ("try / except crée un flot d'exécution alternatif, comme if / else.", "int('abc') dans un try se comprend sans avoir pratiqué if.", "Discutable : analogie didactique plutôt que dépendance."),
    ("C09", "C17"): ("Une compréhension produit une liste.", "Aucun.", "Hors noyau ; maintenir."),
    ("C07", "C17"): ("[x * 2 for x in t] réécrit une boucle for.", "Aucun.", "Hors noyau ; maintenir."),
    ("C08", "C18"): ("Le contenu lu dans un fichier est une chaîne (strip, split).", "Aucun.", "Hors noyau ; maintenir."),
    ("C07", "C18"): ("for ligne in f lit un fichier ligne par ligne.", "f.read() lit tout le fichier sans boucle.", "Hors noyau ; discutable."),
    ("C12", "C19"): ("Décomposer un problème revient à écrire plusieurs fonctions.", "Aucun.", "Maintenir."),
    ("C12", "C20"): ("assert f(2) == 4 teste le résultat d'une fonction.", "assert 2 + 2 == 4 s'écrit sans fonction, mais n'a pas d'intérêt pédagogique.", "Maintenir."),
}
prq = yaml.safe_load((RACINE_BACKEND / "domain_model/prerequis.yaml").read_text(encoding="utf-8"))
lignes = []
for a in prq["arcs"]:
    if a["type"] != "obligatoire":
        continue
    s, c = a["source"], a["cible"]
    ex, contre, prop = EXEMPLES[(s, c)]
    prio = 3 if c not in ref.noyau else (1 if ref.competences[c]["niveau"] <= 2 else 2)
    lignes.append({"priorite": prio, "arc": f"{s} -> {c}", "source": ref.competences[s]["nom"], "cible": ref.competences[c]["nom"],
                   "justification_actuelle": a["justification"], "exemple_proposition": ex, "contre_exemple_proposition": contre,
                   "proposition_binome": prop, "necessite_decision_encadrant": "", "decision_encadrant": "",
                   "motif_ou_desaccord": "", "date_decision": ""})
arcs = pd.DataFrame(lignes).sort_values(["priorite", "arc"])
assert len(arcs) == 22
arcs.to_csv(RACINE_PROJET / "docs/grille_relecture_arcs.csv", index=False)

ex = yaml.safe_load((RACINE_BACKEND / "domain_model/exercises/echantillon_v0.yaml").read_text(encoding="utf-8"))["exercices"]
ego = []
for e in ex:
    ego.append({"exercice": e["id"], "competence_principale": f"{e['competence']} {ref.competences[e['competence']]['nom']}",
                "difficulte_documentee": e["difficulte"], "enonce": e["enonce"].strip(),
                "solution_de_reference": "oui (passe ses tests en exécution isolée)",
                "test_automatique": f"oui ({e['tests'].strip().count('assert')} assertions)",
                "point_d_attention_binome": "", "enonce_non_ambigu_decision": "", "difficulte_validee_decision": "",
                "decision_encadrant": "", "motif_ou_desaccord": "", "date_decision": ""})
ATTENTION = {"EX-C05-01": "Préciser le type attendu de n (entier ou réel).",
             "EX-C07-01": "Le cas n <= 0 est imposé par l'énoncé : à garder ou à retirer pour une difficulté 1 ?",
             "EX-C08-01": "Comportement avec des espaces multiples non précisé.",
             "EX-C09-01": "Le retour None pour une liste vide est-il attendu d'un débutant ?",
             "EX-C12-01": "La règle des années séculaires doit-elle être rappelée dans l'énoncé ?",
             "EX-C16-01": "'3.5' doit-il renvoyer None (choix actuel) ou 3 ?"}
eg = pd.DataFrame(ego)
eg["point_d_attention_binome"] = eg["exercice"].map(ATTENTION)
eg.to_csv(RACINE_PROJET / "docs/grille_relecture_exercices.csv", index=False)
print(arcs[["priorite", "arc", "proposition_binome"]].to_string(index=False))
print(arcs.priorite.value_counts().sort_index().to_dict())

# ---------- Banque v1 (13/12/2026) : 39 exercices écrits par le binôme, tous « a_valider »
NON_VERIFIE = "Consigne de méthode non vérifiable par les tests"
ATTENTION_V1 = {
    "EX-C01-01": "Exercice de type script : les tests lisent les variables, dont les noms sont imposés par l'énoncé.",
    "EX-C01-02": "L'énoncé écrit « × » : préciser qu'en Python on écrit * ; comparaison des flottants avec une tolérance.",
    "EX-C01-03": f"{NON_VERIFIE} (« variable intermédiaire », « sans réécrire de nombre ») : x, y, z = y, z, x passe aussi.",
    "EX-C02-01": "",
    "EX-C02-02": "",
    "EX-C02-03": "La liste des valeurs « vides » de l'énoncé est partielle ([] et {} le sont aussi) : la compléter ou la présenter comme des exemples ?",
    "EX-C03-01": "",
    "EX-C03-02": "Durées de 24 h ou plus non précisées : les heures ne sont pas ramenées à 0-23 (choix actuel).",
    "EX-C03-03": f"{NON_VERIFIE} (« sans if »).",
    "EX-C04-01": "Sortie comparée au caractère près, espace avant « ! » compris : tolérer des écarts d'espaces ?",
    "EX-C04-02": "Le texte de l'invite input('Votre âge ? ') est vérifié à l'identique.",
    "EX-C04-03": "Suppose le formatage à deux décimales ({:.2f}), absent du référentiel : difficulté 3 justifiée ou notion à rattacher à C02 ?",
    "EX-C05-02": "Mentions accentuées exigées à l'identique (« très bien »).",
    "EX-C05-03": "Résultats accentués exigés à l'identique ; un triangle plat (1, 2, 3) est « impossible » (« supérieure ou égale »).",
    "EX-C06-01": f"{NON_VERIFIE} (« avec une boucle while ») : len(str(n)) passe aussi.",
    "EX-C06-02": "",
    "EX-C06-03": "",
    "EX-C07-02": f"{NON_VERIFIE} (« avec une boucle for ») : math.factorial passe aussi.",
    "EX-C07-03": "Borne exclue (de 1 à n − 1) : source d'erreur fréquente, voulue ici ; problème classique, dont la solution est facile à trouver en ligne.",
    "EX-C08-02": "Choix à valider : y compte comme voyelle ; les voyelles accentuées (é, è, à) ne sont pas comptées.",
    "EX-C08-03": "Ignore espaces et majuscules, pas la ponctuation ni les accents ; la chaîne vide est un palindrome.",
    "EX-C09-02": f"{NON_VERIFIE} (« sans utiliser sum() »).",
    "EX-C09-03": "",
    "EX-C11-01": "",
    "EX-C11-02": "« Séparés par des espaces » : split() et split(' ') diffèrent (espaces multiples, phrase vide) ; seul split() passe le test de la phrase vide. Ponctuation non traitée.",
    "EX-C11-03": "",
    "EX-C12-02": f"{NON_VERIFIE} (cube « en appelant carre »).",
    "EX-C12-03": "Même règle des années bissextiles que EX-C12-01 (années séculaires non rappelées) : redondance à garder ?",
    "EX-C13-01": "",
    "EX-C13-02": "Arrondi avec round() sur des flottants : un cas limite (…,xx5) pourrait surprendre ; les cas testés n'en contiennent pas.",
    "EX-C13-03": "L'énoncé décrit le piège de la valeur par défaut mutable : le garder (consigne guidée) ou le retirer (vraie difficulté 3) ?",
    "EX-C16-02": f"{NON_VERIFIE} (« avec try / except ») : un if b == 0 passe aussi.",
    "EX-C16-03": "float('nan') et float('inf') sont acceptés comme nombres (choix non précisé).",
    "EX-C19-01": "Difficulté 1 discutable : deux fonctions et un test de primalité.",
    "EX-C19-02": f"{NON_VERIFIE} (« une petite fonction par calcul »).",
    "EX-C19-03": "",
    "EX-C20-01": "Format nouveau : la fonction de test reçoit la fonction à tester en paramètre (fonction passée en argument, notion absente du référentiel). Les tests vérifient qu'elle rejette des versions fausses.",
    "EX-C20-02": "Même format que EX-C20-01 ; le cas [] -> None est imposé.",
    "EX-C20-03": "Même format que EX-C20-01 ; la fonction de test doit aussi vérifier que la liste reçue n'est pas modifiée.",
}
v1 = yaml.safe_load((RACINE_BACKEND / "domain_model/exercises/banque_v1.yaml").read_text(encoding="utf-8"))["exercices"]
assert set(ATTENTION_V1) == {e["id"] for e in v1}, "un point d'attention par exercice de la banque v1"
lignes_v1 = []
for e in v1:
    # Exécution réelle : la colonne dit ce qui a été observé, pas ce qui est supposé.
    r = executer(e["solution"], e["tests"])
    lignes_v1.append({"exercice": e["id"], "competence_principale": f"{e['competence']} {ref.competences[e['competence']]['nom']}",
                      "difficulte_documentee": e["difficulte"], "type": e["type"],
                      "prerequis_mobilises": " ".join(e["prerequis_mobilises"]), "enonce": e["enonce"].strip(),
                      "solution_de_reference": "oui (passe ses tests en exécution isolée)" if r.reussi else f"NON ({r.statut})",
                      "test_automatique": f"oui ({e['tests'].count('assert')} assert)",
                      "point_d_attention_binome": ATTENTION_V1[e["id"]], "enonce_non_ambigu_decision": "",
                      "difficulte_validee_decision": "", "decision_encadrant": "", "motif_ou_desaccord": "", "date_decision": ""})
g1 = pd.DataFrame(lignes_v1)
g1.to_csv(RACINE_PROJET / "docs/grille_relecture_exercices_v1.csv", index=False)
print(f"Banque v1 : {len(g1)} exercices, solutions qui passent leurs tests : {g1.solution_de_reference.str.startswith('oui').sum()}, "
      f"avec point d'attention : {(g1.point_d_attention_binome != '').sum()}")
