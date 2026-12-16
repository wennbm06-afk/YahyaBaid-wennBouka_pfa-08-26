"""S8, étape A2 — Dossier de relecture des 39 exercices de la banque v1 (expertise S7, Q1).

Rôle : remettre à l'encadrant, pour chaque exercice, l'énoncé, la solution de référence, les tests et les points
d'attention ; pour les 8 consignes de méthode que les tests ne vérifient pas, deux options sans trancher :
  A. retirer la contrainte (énoncé proposé) ;
  B. la vérifier par analyse statique du code (AST) et des tests de mutation : un contournement qui viole la
     consigne joue le rôle du mutant ; la règle doit l'écarter et accepter la solution de référence.
Tout ce qui est affirmé est EXÉCUTÉ ici : chaque solution et chaque contournement passent par le bac à sable
contre les tests actuels ; chaque règle candidate est évaluée sur la solution et le contournement.
Les règles AST sont un prototype de démonstration : rien n'est branché dans la correction.
Entrées : domain_model/exercises/banque_v1.yaml, docs/grille_relecture_exercices_v1.csv (points d'attention du
13/12/2026), scripts/donnees/revue_banque_v1.yaml (options rédigées par le binôme).
Sortie : docs/dossier_banque_v1.md.   Usage : python backend/scripts/generer_dossier_banque_v1.py
"""
import ast
import csv
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.domain_model.graph import charger_referentiel  # noqa: E402
from pfa08.domain_model.sandbox import executer  # noqa: E402

DOSSIER = RACINE_PROJET / "docs/dossier_banque_v1.md"
MARQUE_CONSIGNE = "Consigne de méthode non vérifiable"     # préfixe utilisé dans la grille du 13/12/2026

ref = charger_referentiel(RACINE_BACKEND / "domain_model")
v1 = yaml.safe_load((RACINE_BACKEND / "domain_model/exercises/banque_v1.yaml").read_text(encoding="utf-8"))["exercices"]
donnees = yaml.safe_load((RACINE_BACKEND / "scripts/donnees/revue_banque_v1.yaml").read_text(encoding="utf-8"))
with open(RACINE_PROJET / "docs/grille_relecture_exercices_v1.csv", encoding="utf-8", newline="") as f:
    attention = {ligne["exercice"]: ligne["point_d_attention_binome"] for ligne in csv.DictReader(f)}
consignes = donnees["consignes_methode"]
assert set(consignes) == {e for e, t in attention.items() if t.startswith(MARQUE_CONSIGNE)}, "8 consignes de la grille"


def noms_appeles(noeud: ast.AST) -> set[str]:
    """Noms des fonctions appelées sous ce nœud : f(...) donne f, math.factorial(...) donne factorial."""
    noms = set()
    for n in ast.walk(noeud):
        if isinstance(n, ast.Call):
            if isinstance(n.func, ast.Name):
                noms.add(n.func.id)
            elif isinstance(n.func, ast.Attribute):
                noms.add(n.func.attr)
    return noms


def violations(code: str, regle: dict) -> list[str]:
    """Écarts du code à la règle candidate (liste vide : règle respectée). Le code est analysé, jamais exécuté."""
    arbre = ast.parse(code)
    types = {type(n).__name__ for n in ast.walk(arbre)}
    ecarts = [f"pas de {t}" for t in regle.get("exige_noeuds", []) if t not in types]
    ecarts += [f"{t} interdit" for t in regle.get("interdit_noeuds", []) if t in types]
    ecarts += [f"appel à {a} interdit" for a in regle.get("interdit_appels", []) if a in noms_appeles(arbre)]
    fonctions = {n.name: n for n in ast.walk(arbre) if isinstance(n, ast.FunctionDef)}
    for f, requis in regle.get("appels_requis", {}).items():
        manquants = [r for r in requis if f not in fonctions or r not in noms_appeles(fonctions[f])]
        ecarts += [f"{f} n'appelle pas {r}" for r in manquants]
    if "min_fonctions" in regle and len(fonctions) < regle["min_fonctions"]:
        ecarts.append(f"{len(fonctions)} fonction(s) au lieu d'au moins {regle['min_fonctions']}")
    if "max_constantes_numeriques" in regle:
        n = sum(1 for x in ast.walk(arbre) if isinstance(x, ast.Constant) and type(x.value) in (int, float))
        if n > regle["max_constantes_numeriques"]:
            ecarts.append(f"{n} nombres écrits au lieu d'au plus {regle['max_constantes_numeriques']}")
    return ecarts


def bloc(code: str) -> list[str]:
    return ["```python", code.rstrip("\n"), "```"]


# ---------- Exécutions (observées, pas supposées)
par_id = {e["id"]: e for e in v1}
solutions_ok = {e["id"]: executer(e["solution"], e["tests"]).reussi for e in v1}
demo = {}
for eid, c in consignes.items():
    e = par_id[eid]
    demo[eid] = {"contournement_passe": executer(c["contournement"], e["tests"]).reussi,
                 "regle_sur_solution": violations(e["solution"], c["regle_ast"]),
                 "regle_sur_contournement": violations(c["contournement"], c["regle_ast"])}
n_ok = sum(solutions_ok.values())
n_contournements = sum(d["contournement_passe"] for d in demo.values())
n_regles = sum(not d["regle_sur_solution"] and bool(d["regle_sur_contournement"]) for d in demo.values())
lignes_prototype = sum(1 for _ in open(__file__, encoding="utf-8"))
types_regles = sorted({k for c in consignes.values() for k in c["regle_ast"]})

md = [
    "# Dossier de relecture de la banque d'exercices v1",
    "",
    "> Fichier généré par `backend/scripts/generer_dossier_banque_v1.py` (S8, étape A2) ; ne pas l'éditer à la main.",
    "> Décisions à inscrire dans `docs/grille_relecture_exercices_v1.csv` (colonnes de décision, vides).",
    "",
    "## Objet",
    "",
    f"L'expertise S7 (Q1) demande, avant toute relecture, les énoncés, solutions, tests et la grille des "
    f"{len(v1)} exercices de `backend/domain_model/exercises/banque_v1.yaml`. Tous ont le statut « a_valider » : "
    "aucun n'est validé. Ce dossier ne tranche rien : il présente des options.",
    "",
    f"- Solutions de référence qui passent leurs tests (exécutées dans le bac à sable à la génération) : {n_ok}/{len(v1)}.",
    f"- Consignes de méthode non vérifiées par les tests : {len(consignes)}. Pour chacune, un contournement qui "
    f"viole la consigne a été exécuté : il passe les tests actuels dans {n_contournements} cas sur {len(consignes)}.",
    f"- Règles AST candidates qui acceptent la solution de référence et écartent le contournement : "
    f"{n_regles}/{len(consignes)}.",
    "",
    "## 1. Les 8 consignes de méthode : deux options par consigne",
    "",
    "**Option A — retirer la contrainte.** Coût : modifier 8 énoncés dans `banque_v1.yaml` (texte seulement), "
    "aucun code. Effet : l'exercice évalue le résultat, pas la méthode ; certains deviennent plus faciles "
    "(EX-C09-02 avec sum(), EX-C06-01 avec len(str(n))) et leur difficulté serait à revoir.",
    "",
    "**Option B — vérifier la contrainte par analyse AST et tests de mutation.** Une règle par exercice, "
    "déclarée dans le YAML ; le code soumis est analysé avant le bac à sable ; chaque règle est testée sur la "
    "solution de référence (acceptée) et sur des mutants qui violent la consigne (écartés). Mesuré : le "
    f"script qui génère ce dossier, prototype compris, compte {lignes_prototype} lignes ; les 8 règles utilisent "
    f"{len(types_regles)} types ({', '.join(types_regles)}). Non mesuré (estimation du binôme) : l'intégration à la correction demande un module d'analyse, "
    "un champ de règles par exercice, des tests par règle et un statut pour une consigne violée.",
    "",
    "Limites de l'option B :",
    "",
    *[f"- {x}" for x in donnees["limites_verification"]],
    "",
]
for eid, c in consignes.items():
    d = demo[eid]
    md += [
        f"### {eid} — consigne {c['consigne']}",
        "",
        f"**Option A, énoncé proposé** : {c['option_retrait']}",
        "",
        "**Option B, règle candidate** : `" + yaml.safe_dump(c["regle_ast"], allow_unicode=True,
                                                          default_flow_style=True).strip() + "`",
        "",
        "Contournement (mutant) exécuté contre les tests actuels :",
        "",
        *bloc(c["contournement"]),
        "",
        f"- Le contournement passe les tests actuels : **{'oui' if d['contournement_passe'] else 'non'}**.",
        f"- Règle sur la solution de référence : {'acceptée' if not d['regle_sur_solution'] else 'REFUSÉE (' + '; '.join(d['regle_sur_solution']) + ')'}.",
        f"- Règle sur le contournement : {'écarté (' + '; '.join(d['regle_sur_contournement']) + ')' if d['regle_sur_contournement'] else 'NON écarté'}.",
        "- Décision de l'encadrant : — (A, B ou autre)",
        "",
    ]
md += ["## 2. Points à préciser nommés par l'expertise S7", ""]
for p in donnees["points_s7"]:
    md += [f"### {p['sujet']}", "", f"Constat : {p['constat']}", "", "Options :", "",
           *[f"{i}. {o}" for i, o in enumerate(p["options"], 1)], "", "Décision de l'encadrant : —", ""]
md += ["## 3. Les 39 exercices", ""]
for e in v1:
    points = [x for x in (attention[e["id"]], donnees["observations"].get(e["id"], "")) if x]
    md += [
        f"### {e['id']} — {e['competence']} {ref.competences[e['competence']]['nom']} · difficulté {e['difficulte']}",
        "",
        f"- Type : {e['type']} · prérequis mobilisés : {', '.join(e['prerequis_mobilises']) or 'aucun'} · "
        f"statut : {e['statut']} · aides : {', '.join(e['aides'])}",
        f"- Solution de référence qui passe ses tests : {'oui' if solutions_ok[e['id']] else 'NON'}",
        f"- Points d'attention : {' — '.join(points) if points else 'aucun relevé'}",
        "",
        f"**Énoncé.** {e['enonce'].strip()}",
        "",
        "**Solution de référence.**",
        "",
        *bloc(e["solution"]),
        "",
        f"**Tests** ({e['tests'].count('assert')} assert).",
        "",
        *bloc(e["tests"]),
        "",
    ]
DOSSIER.write_text("\n".join(md), encoding="utf-8")
print(f"{len(v1)} exercices ; solutions qui passent : {n_ok} ; contournements qui passent : {n_contournements}/"
      f"{len(consignes)} ; règles qui séparent solution et contournement : {n_regles}/{len(consignes)}")
