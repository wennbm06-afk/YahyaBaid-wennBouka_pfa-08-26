"""S5 — Grilles de relecture pédagogique (recommandation R8) : 22 arcs obligatoires et 6 exercices.

Grille de l'encadrant (expertise S4 §5.6) : nécessité du prérequis, exemple, contre-exemple, justification
didactique. Les colonnes « proposition » sont remplies par le binôme ; les colonnes « décision » restent
vides et appartiennent à l'encadrant. Priorité 1 = arc dont la cible appartient au noyau et est de niveau
1 ou 2 (il bloquerait des activités d'initiation) ; 2 = autre arc du noyau ; 3 = arc hors noyau.
Usage : python backend/scripts/generer_grille_relecture.py
Sortie : docs/grille_relecture_arcs.csv, docs/grille_relecture_exercices.csv
"""
import sys
from pathlib import Path

import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.domain_model.graph import charger_referentiel  # noqa: E402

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
