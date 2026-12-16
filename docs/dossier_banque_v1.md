# Dossier de relecture de la banque d'exercices v1

> Fichier généré par `backend/scripts/generer_dossier_banque_v1.py` (S8, étape A2) ; ne pas l'éditer à la main.
> Décisions à inscrire dans `docs/grille_relecture_exercices_v1.csv` (colonnes de décision, vides).

## Objet

L'expertise S7 (Q1) demande, avant toute relecture, les énoncés, solutions, tests et la grille des 39 exercices de `backend/domain_model/exercises/banque_v1.yaml`. Tous ont le statut « a_valider » : aucun n'est validé. Ce dossier ne tranche rien : il présente des options.

- Solutions de référence qui passent leurs tests (exécutées dans le bac à sable à la génération) : 39/39.
- Consignes de méthode non vérifiées par les tests : 8. Pour chacune, un contournement qui viole la consigne a été exécuté : il passe les tests actuels dans 8 cas sur 8.
- Règles AST candidates qui acceptent la solution de référence et écartent le contournement : 8/8.

## 1. Les 8 consignes de méthode : deux options par consigne

**Option A — retirer la contrainte.** Coût : modifier 8 énoncés dans `banque_v1.yaml` (texte seulement), aucun code. Effet : l'exercice évalue le résultat, pas la méthode ; certains deviennent plus faciles (EX-C09-02 avec sum(), EX-C06-01 avec len(str(n))) et leur difficulté serait à revoir.

**Option B — vérifier la contrainte par analyse AST et tests de mutation.** Une règle par exercice, déclarée dans le YAML ; le code soumis est analysé avant le bac à sable ; chaque règle est testée sur la solution de référence (acceptée) et sur des mutants qui violent la consigne (écartés). Mesuré : le script qui génère ce dossier, prototype compris, compte 174 lignes ; les 8 règles utilisent 6 types (appels_requis, exige_noeuds, interdit_appels, interdit_noeuds, max_constantes_numeriques, min_fonctions). Non mesuré (estimation du binôme) : l'intégration à la correction demande un module d'analyse, un champ de règles par exercice, des tests par règle et un statut pour une consigne violée.

Limites de l'option B :

- Un seul contournement (mutant) par consigne a été écrit : une vraie campagne de mutation demanderait plusieurs mutants par règle.
- Une règle AST vérifie la présence d'une construction, pas son rôle : une boucle while inutile suivie de len(str(n)) est refusée par interdit_appels, mais une variante non prévue peut passer.
- appels_requis impose des noms de fonctions : l'énoncé devrait alors les fixer (EX-C19-02 ne nomme aujourd'hui que statistiques).
- Une consigne violée doit recevoir un statut : échec, ou réussite avec avertissement. Ce choix touche la mise à jour BKT (incidents de correction, étape B2) et relève de l'encadrant.
- L'analyse (ast.parse) n'exécute pas le code soumis : elle peut précéder le bac à sable sans risque d'exécution.

### EX-C01-03 — consigne « Utilisez une variable intermédiaire », « sans réécrire de nombre »

**Option A, énoncé proposé** : Écrivez x = 1, y = 2 et z = 3. Faites ensuite « tourner » les valeurs : x prend l'ancienne valeur de y, y celle de z, et z l'ancienne valeur de x.

**Option B, règle candidate** : `{interdit_noeuds: [Tuple], max_constantes_numeriques: 3}`

Contournement (mutant) exécuté contre les tests actuels :

```python
x, y, z = 1, 2, 3
x, y, z = y, z, x
```

- Le contournement passe les tests actuels : **oui**.
- Règle sur la solution de référence : acceptée.
- Règle sur le contournement : écarté (Tuple interdit).
- Décision de l'encadrant : — (A, B ou autre)

### EX-C03-03 — consigne « en une seule expression booléenne (sans if) »

**Option A, énoncé proposé** : Écrire est_entre(x, a, b) qui renvoie True si x est compris entre a et b (bornes incluses), quel que soit l'ordre de a et b.

**Option B, règle candidate** : `{interdit_noeuds: [If, IfExp]}`

Contournement (mutant) exécuté contre les tests actuels :

```python
def est_entre(x, a, b):
    if a <= b:
        return a <= x <= b
    return b <= x <= a
```

- Le contournement passe les tests actuels : **oui**.
- Règle sur la solution de référence : acceptée.
- Règle sur le contournement : écarté (If interdit).
- Décision de l'encadrant : — (A, B ou autre)

### EX-C06-01 — consigne « avec une boucle while (divisions entières par 10) »

**Option A, énoncé proposé** : Écrire nombre_de_chiffres(n) qui renvoie le nombre de chiffres d'un entier n positif ou nul. nombre_de_chiffres(0) vaut 1.

**Option B, règle candidate** : `{exige_noeuds: [While], interdit_appels: [len, str]}`

Contournement (mutant) exécuté contre les tests actuels :

```python
def nombre_de_chiffres(n):
    return len(str(n))
```

- Le contournement passe les tests actuels : **oui**.
- Règle sur la solution de référence : acceptée.
- Règle sur le contournement : écarté (pas de While; appel à len interdit; appel à str interdit).
- Décision de l'encadrant : — (A, B ou autre)

### EX-C07-02 — consigne « avec une boucle for »

**Option A, énoncé proposé** : Écrire factorielle(n) qui renvoie n! = 1 × 2 × … × n ; factorielle(0) vaut 1.

**Option B, règle candidate** : `{exige_noeuds: [For], interdit_appels: [factorial, prod]}`

Contournement (mutant) exécuté contre les tests actuels :

```python
import math

def factorielle(n):
    return math.factorial(n)
```

- Le contournement passe les tests actuels : **oui**.
- Règle sur la solution de référence : acceptée.
- Règle sur le contournement : écarté (pas de For; appel à factorial interdit).
- Décision de l'encadrant : — (A, B ou autre)

### EX-C09-02 — consigne « sans utiliser sum() »

**Option A, énoncé proposé** : Écrire somme_liste(liste) qui renvoie la somme des nombres de la liste ; la somme d'une liste vide vaut 0.

**Option B, règle candidate** : `{interdit_appels: [sum]}`

Contournement (mutant) exécuté contre les tests actuels :

```python
def somme_liste(liste):
    return sum(liste)
```

- Le contournement passe les tests actuels : **oui**.
- Règle sur la solution de référence : acceptée.
- Règle sur le contournement : écarté (appel à sum interdit).
- Décision de l'encadrant : — (A, B ou autre)

### EX-C12-02 — consigne cube « en appelant carre »

**Option A, énoncé proposé** : Écrire carre(x) qui renvoie le carré de x, et cube(x) qui renvoie le cube de x.

**Option B, règle candidate** : `{appels_requis: {cube: [carre]}}`

Contournement (mutant) exécuté contre les tests actuels :

```python
def carre(x):
    return x * x

def cube(x):
    return x * x * x
```

- Le contournement passe les tests actuels : **oui**.
- Règle sur la solution de référence : acceptée.
- Règle sur le contournement : écarté (cube n'appelle pas carre).
- Décision de l'encadrant : — (A, B ou autre)

### EX-C16-02 — consigne « en interceptant l'erreur ZeroDivisionError avec try / except »

**Option A, énoncé proposé** : Écrire division_sure(a, b) qui renvoie a / b, ou None si b vaut zéro.

**Option B, règle candidate** : `{exige_noeuds: [Try]}`

Contournement (mutant) exécuté contre les tests actuels :

```python
def division_sure(a, b):
    if b == 0:
        return None
    return a / b
```

- Le contournement passe les tests actuels : **oui**.
- Règle sur la solution de référence : acceptée.
- Règle sur le contournement : écarté (pas de Try).
- Décision de l'encadrant : — (A, B ou autre)

### EX-C19-02 — consigne « une petite fonction par calcul, appelée par statistiques »

**Option A, énoncé proposé** : Écrire statistiques(notes) qui renvoie le dictionnaire {'min': …, 'max': …, 'moyenne': …} d'une liste non vide de notes, la moyenne étant arrondie à 2 décimales.

**Option B, règle candidate** : `{appels_requis: {statistiques: [plus_petite, plus_grande, moyenne]}, min_fonctions: 4}`

Contournement (mutant) exécuté contre les tests actuels :

```python
def statistiques(notes):
    return {"min": min(notes), "max": max(notes), "moyenne": round(sum(notes) / len(notes), 2)}
```

- Le contournement passe les tests actuels : **oui**.
- Règle sur la solution de référence : acceptée.
- Règle sur le contournement : écarté (statistiques n'appelle pas plus_petite; statistiques n'appelle pas plus_grande; statistiques n'appelle pas moyenne; 1 fonction(s) au lieu d'au moins 4).
- Décision de l'encadrant : — (A, B ou autre)

## 2. Points à préciser nommés par l'expertise S7

### C08 — accents et « y » (EX-C08-02, EX-C08-03)

Constat : EX-C08-02 compte « y » comme voyelle et ne compte pas é, è, à ; EX-C08-03 ignore espaces et majuscules, pas la ponctuation ni les accents.

Options :

1. Garder les choix actuels et les écrire dans les énoncés (« y compris y », « lettres non accentuées seulement »).
2. Retirer « y » des voyelles (modifier solution et tests de EX-C08-02).
3. Compter aussi les voyelles accentuées (ajouter des tests avec é, è, à).

Décision de l'encadrant : —

### C11 — découpage des mots (EX-C11-02)

Constat : split() et split(' ') diffèrent sur les espaces multiples et la phrase vide ; seul split() passe le test de la phrase vide.

Options :

1. Écrire dans l'énoncé « séparés par un ou plusieurs espaces » (split() attendu).
2. Garantir dans l'énoncé un seul espace entre deux mots et retirer le test de la phrase vide (les deux découpages passent).

Décision de l'encadrant : —

### C16 — valeurs non finies (EX-C16-03)

Constat : float('nan') et float('inf') sont acceptés comme nombres par la solution de référence.

Options :

1. Écrire dans l'énoncé que « nan » et « inf » comptent comme des nombres (comportement actuel).
2. Les exclure : la solution teste math.isfinite ; ajouter un test.

Décision de l'encadrant : —

### C19 — difficulté (EX-C19-01)

Constat : EX-C19-01 (difficulté 1) demande deux fonctions et un test de primalité ; sa solution de référence utilise une compréhension de liste (C17, hors noyau).

Options :

1. Garder la difficulté 1.
2. Passer EX-C19-01 en difficulté 2 et EX-C19-02 en difficulté 1 (une difficulté par exercice et par compétence reste respectée).
3. Garder la difficulté 1 et réécrire la solution de référence sans compréhension.

Décision de l'encadrant : —

### C04 — prérequis (EX-C04-01 à EX-C04-03)

Constat : Les 3 exercices déclarent C01 et C02 ; le graphe a C01 -> C04 (obligatoire) et C02 -> C04 (recommandé) ; EX-C04-03 suppose le formatage {:.2f}, absent du référentiel.

Options :

1. Garder le graphe tel quel ; le formatage reste une aide de l'énoncé.
2. Requalifier C02 -> C04 (décision d'arc, voir docs/dossier_arcs_r8.md).
3. Retirer le formatage à deux décimales de EX-C04-03 (affichage simple du total).

Décision de l'encadrant : —

### C20 — format (EX-C20-01 à EX-C20-03)

Constat : La fonction de test reçoit la fonction à tester en paramètre (fonction passée en argument, notion absente du référentiel) ; les tests vérifient qu'elle rejette des versions fausses.

Options :

1. Garder ce format et l'expliquer dans l'énoncé par un exemple d'appel.
2. Fournir la fonction à tester dans l'énoncé et demander des assert au niveau du module (les tests ne peuvent plus présenter de versions fausses).

Décision de l'encadrant : —

## 3. Les 39 exercices

### EX-C01-01 — C01 Variables et affectation · difficulté 1

- Type : script · prérequis mobilisés : aucun · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Exercice de type script : les tests lisent les variables, dont les noms sont imposés par l'énoncé.

**Énoncé.** Créez une variable prenom qui contient le texte 'Ada' et une variable age qui contient le nombre entier 36.

**Solution de référence.**

```python
prenom = "Ada"
age = 36
```

**Tests** (2 assert).

```python
assert prenom == "Ada"
assert age == 36 and isinstance(age, int)
```

### EX-C01-02 — C01 Variables et affectation · difficulté 2

- Type : script · prérequis mobilisés : aucun · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : L'énoncé écrit « × » : préciser qu'en Python on écrit * ; comparaison des flottants avec une tolérance.

**Énoncé.** Créez prix_ht valant 50 et taux valant 0.2, puis prix_ttc = prix_ht × (1 + taux). Le prix hors taxe augmente ensuite de 10 : réaffectez prix_ht à partir de sa valeur actuelle, puis calculez nouveau_ttc avec la même formule.

**Solution de référence.**

```python
prix_ht = 50
taux = 0.2
prix_ttc = prix_ht * (1 + taux)
prix_ht = prix_ht + 10
nouveau_ttc = prix_ht * (1 + taux)
```

**Tests** (4 assert).

```python
assert taux == 0.2
assert abs(prix_ttc - 60) < 1e-9
assert prix_ht == 60
assert abs(nouveau_ttc - 72) < 1e-9
```

### EX-C01-03 — C01 Variables et affectation · difficulté 3

- Type : script · prérequis mobilisés : aucun · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Consigne de méthode non vérifiable par les tests (« variable intermédiaire », « sans réécrire de nombre ») : x, y, z = y, z, x passe aussi.

**Énoncé.** Écrivez x = 1, y = 2 et z = 3. Faites ensuite « tourner » les valeurs sans réécrire de nombre : x prend l'ancienne valeur de y, y celle de z, et z l'ancienne valeur de x. Utilisez une variable intermédiaire.

**Solution de référence.**

```python
x = 1
y = 2
z = 3
intermediaire = x
x = y
y = z
z = intermediaire
```

**Tests** (1 assert).

```python
assert (x, y, z) == (2, 3, 1)
```

### EX-C02-01 — C02 Types de base (int, float, str, bool) · difficulté 1

- Type : script · prérequis mobilisés : C01 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : aucun relevé

**Énoncé.** Créez texte = '42' (une chaîne). Créez nombre, l'entier correspondant (conversion avec int), double, qui vaut deux fois nombre, et message, la chaîne 'Le double vaut 84' construite avec str(double).

**Solution de référence.**

```python
texte = "42"
nombre = int(texte)
double = 2 * nombre
message = "Le double vaut " + str(double)
```

**Tests** (4 assert).

```python
assert texte == "42"
assert nombre == 42 and isinstance(nombre, int)
assert double == 84
assert message == "Le double vaut 84"
```

### EX-C02-02 — C02 Types de base (int, float, str, bool) · difficulté 2

- Type : fonction · prérequis mobilisés : C01 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : aucun relevé

**Énoncé.** Écrire moyenne_texte(a, b) qui reçoit deux nombres écrits sous forme de chaînes (ex. '12' et '15.5') et renvoie leur moyenne sous forme de nombre décimal (float).

**Solution de référence.**

```python
def moyenne_texte(a, b):
    return (float(a) + float(b)) / 2
```

**Tests** (4 assert).

```python
assert moyenne_texte("12", "15.5") == 13.75
assert moyenne_texte("10", "10") == 10.0
assert isinstance(moyenne_texte("1", "2"), float)
assert moyenne_texte("-4", "4") == 0.0
```

### EX-C02-03 — C02 Types de base (int, float, str, bool) · difficulté 3

- Type : fonction · prérequis mobilisés : C01 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : La liste des valeurs « vides » de l'énoncé est partielle ([] et {} le sont aussi) : la compléter ou la présenter comme des exemples ?

**Énoncé.** Écrire est_vide(valeur) qui renvoie True si valeur est « vide » au sens de Python ('' , 0, 0.0, None, False) et False sinon, en utilisant la conversion bool(). Attention : la chaîne '0' n'est pas vide.

**Solution de référence.**

```python
def est_vide(valeur):
    return not bool(valeur)
```

**Tests** (6 assert).

```python
assert est_vide("") is True
assert est_vide(0.0) is True
assert est_vide(None) is True
assert est_vide("0") is False
assert est_vide(" ") is False
assert est_vide(3) is False
```

### EX-C03-01 — C03 Expressions et opérateurs · difficulté 1

- Type : script · prérequis mobilisés : C02 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : aucun relevé

**Énoncé.** Un rectangle mesure 7 de long et 4 de large. Créez longueur et largeur, puis perimetre et aire calculés à partir de ces deux variables.

**Solution de référence.**

```python
longueur = 7
largeur = 4
perimetre = 2 * (longueur + largeur)
aire = longueur * largeur
```

**Tests** (3 assert).

```python
assert (longueur, largeur) == (7, 4)
assert perimetre == 22
assert aire == 28
```

### EX-C03-02 — C03 Expressions et opérateurs · difficulté 2

- Type : fonction · prérequis mobilisés : C02 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Durées de 24 h ou plus non précisées : les heures ne sont pas ramenées à 0-23 (choix actuel).

**Énoncé.** Écrire convertir_duree(secondes) qui renvoie le triplet (heures, minutes, secondes) correspondant à un nombre total de secondes, ex. 3725 -> (1, 2, 5). Utilisez // et %.

**Solution de référence.**

```python
def convertir_duree(secondes):
    return secondes // 3600, secondes % 3600 // 60, secondes % 60
```

**Tests** (5 assert).

```python
assert convertir_duree(3725) == (1, 2, 5)
assert convertir_duree(0) == (0, 0, 0)
assert convertir_duree(59) == (0, 0, 59)
assert convertir_duree(3600) == (1, 0, 0)
assert convertir_duree(86399) == (23, 59, 59)
```

### EX-C03-03 — C03 Expressions et opérateurs · difficulté 3

- Type : fonction · prérequis mobilisés : C02 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Consigne de méthode non vérifiable par les tests (« sans if »).

**Énoncé.** Écrire est_entre(x, a, b) qui renvoie True si x est compris entre a et b (bornes incluses), quel que soit l'ordre de a et b, en une seule expression booléenne (sans if).

**Solution de référence.**

```python
def est_entre(x, a, b):
    return a <= x <= b or b <= x <= a
```

**Tests** (6 assert).

```python
assert est_entre(5, 1, 10) is True
assert est_entre(5, 10, 1) is True
assert est_entre(1, 1, 10) is True
assert est_entre(3, 3, 3) is True
assert est_entre(0, 1, 10) is False
assert est_entre(11, 10, 1) is False
```

### EX-C04-01 — C04 Entrées / sorties (input, print) · difficulté 1

- Type : fonction · prérequis mobilisés : C01, C02 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Sortie comparée au caractère près, espace avant « ! » compris : tolérer des écarts d'espaces ?

**Énoncé.** Écrire saluer(prenom) qui AFFICHE avec print le message 'Bonjour, <prenom> !' (par exemple 'Bonjour, Ada !') et ne renvoie rien.

**Solution de référence.**

```python
def saluer(prenom):
    print("Bonjour, " + prenom + " !")
```

**Tests** (2 assert).

```python
import contextlib, io
_sortie = io.StringIO()
with contextlib.redirect_stdout(_sortie):
    _renvoye = saluer("Ada")
assert _sortie.getvalue() == "Bonjour, Ada !\n"
assert _renvoye is None
```

### EX-C04-02 — C04 Entrées / sorties (input, print) · difficulté 2

- Type : fonction · prérequis mobilisés : C01, C02 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Le texte de l'invite input('Votre âge ? ') est vérifié à l'identique.

**Énoncé.** Écrire age_l_an_prochain() qui demande l'âge avec input('Votre âge ? ') et renvoie, sous forme d'entier, l'âge qu'aura la personne l'an prochain.

**Solution de référence.**

```python
def age_l_an_prochain():
    age = int(input("Votre âge ? "))
    return age + 1
```

**Tests** (2 assert).

```python
import builtins
_invites = []
def _faux_input(invite=""):
    _invites.append(invite)
    return "17"
builtins.input = _faux_input
assert age_l_an_prochain() == 18
assert _invites == ["Votre âge ? "]
```

### EX-C04-03 — C04 Entrées / sorties (input, print) · difficulté 3

- Type : fonction · prérequis mobilisés : C01, C02 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Suppose le formatage à deux décimales ({:.2f}), absent du référentiel : difficulté 3 justifiée ou notion à rattacher à C02 ?

**Énoncé.** Écrire afficher_ligne(article, quantite, prix_unitaire) qui affiche 'article x quantite = total €', le total ayant deux décimales : afficher_ligne('stylo', 3, 1.5) affiche 'stylo x 3 = 4.50 €'.

**Solution de référence.**

```python
def afficher_ligne(article, quantite, prix_unitaire):
    print(f"{article} x {quantite} = {quantite * prix_unitaire:.2f} €")
```

**Tests** (1 assert).

```python
import contextlib, io
_sortie = io.StringIO()
with contextlib.redirect_stdout(_sortie):
    afficher_ligne("stylo", 3, 1.5)
    afficher_ligne("gomme", 1, 0.8)
    afficher_ligne("cahier", 2, 2.25)
assert _sortie.getvalue().splitlines() == ["stylo x 3 = 4.50 €", "gomme x 1 = 0.80 €", "cahier x 2 = 4.50 €"]
```

### EX-C05-02 — C05 Structures conditionnelles · difficulté 2

- Type : fonction · prérequis mobilisés : C03 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Mentions accentuées exigées à l'identique (« très bien »).

**Énoncé.** Écrire mention(note) qui renvoie la mention d'une note sur 20 : 'très bien' (16 ou plus), 'bien' (14 ou plus), 'assez bien' (12 ou plus), 'passable' (10 ou plus), 'insuffisant' sinon.

**Solution de référence.**

```python
def mention(note):
    if note >= 16:
        return "très bien"
    elif note >= 14:
        return "bien"
    elif note >= 12:
        return "assez bien"
    elif note >= 10:
        return "passable"
    return "insuffisant"
```

**Tests** (7 assert).

```python
assert mention(20) == "très bien"
assert mention(16) == "très bien"
assert mention(15.9) == "bien"
assert mention(14) == "bien"
assert mention(12) == "assez bien"
assert mention(10) == "passable"
assert mention(9.99) == "insuffisant"
```

### EX-C05-03 — C05 Structures conditionnelles · difficulté 3

- Type : fonction · prérequis mobilisés : C03 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Résultats accentués exigés à l'identique ; un triangle plat (1, 2, 3) est « impossible » (« supérieure ou égale »).

**Énoncé.** Écrire type_triangle(a, b, c) qui renvoie 'impossible' si ces longueurs ne forment pas un triangle (une longueur supérieure ou égale à la somme des deux autres), sinon 'équilatéral', 'isocèle' ou 'quelconque'.

**Solution de référence.**

```python
def type_triangle(a, b, c):
    if a >= b + c or b >= a + c or c >= a + b:
        return "impossible"
    if a == b == c:
        return "équilatéral"
    if a == b or b == c or a == c:
        return "isocèle"
    return "quelconque"
```

**Tests** (7 assert).

```python
assert type_triangle(3, 3, 3) == "équilatéral"
assert type_triangle(3, 3, 5) == "isocèle"
assert type_triangle(5, 3, 3) == "isocèle"
assert type_triangle(2, 3, 2) == "isocèle"
assert type_triangle(3, 4, 5) == "quelconque"
assert type_triangle(1, 2, 3) == "impossible"
assert type_triangle(1, 1, 5) == "impossible"
```

### EX-C06-01 — C06 Boucle while · difficulté 1

- Type : fonction · prérequis mobilisés : C05 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Consigne de méthode non vérifiable par les tests (« avec une boucle while ») : len(str(n)) passe aussi.

**Énoncé.** Écrire nombre_de_chiffres(n) qui renvoie le nombre de chiffres d'un entier n positif ou nul, avec une boucle while (divisions entières par 10). nombre_de_chiffres(0) vaut 1.

**Solution de référence.**

```python
def nombre_de_chiffres(n):
    chiffres = 1
    while n >= 10:
        n = n // 10
        chiffres += 1
    return chiffres
```

**Tests** (5 assert).

```python
assert nombre_de_chiffres(0) == 1
assert nombre_de_chiffres(7) == 1
assert nombre_de_chiffres(10) == 2
assert nombre_de_chiffres(999) == 3
assert nombre_de_chiffres(12345) == 5
```

### EX-C06-02 — C06 Boucle while · difficulté 2

- Type : fonction · prérequis mobilisés : C05 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : aucun relevé

**Énoncé.** Écrire doublements(depart, objectif) qui renvoie combien de fois il faut doubler depart (strictement positif) pour atteindre ou dépasser objectif. Ex. doublements(3, 20) vaut 3 (3 -> 6 -> 12 -> 24).

**Solution de référence.**

```python
def doublements(depart, objectif):
    n = 0
    while depart < objectif:
        depart = depart * 2
        n += 1
    return n
```

**Tests** (5 assert).

```python
assert doublements(3, 20) == 3
assert doublements(5, 5) == 0
assert doublements(10, 1) == 0
assert doublements(1, 1024) == 10
assert doublements(1, 1025) == 11
```

### EX-C06-03 — C06 Boucle while · difficulté 3

- Type : fonction · prérequis mobilisés : C05 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : aucun relevé

**Énoncé.** Écrire syracuse(n) qui renvoie le nombre d'étapes pour atteindre 1 depuis n (n >= 1) en appliquant la règle : si n est pair, n devient n // 2 ; sinon n devient 3n + 1.

**Solution de référence.**

```python
def syracuse(n):
    etapes = 0
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        etapes += 1
    return etapes
```

**Tests** (5 assert).

```python
assert syracuse(1) == 0
assert syracuse(2) == 1
assert syracuse(3) == 7
assert syracuse(6) == 8
assert syracuse(27) == 111
```

### EX-C07-02 — C07 Boucle for et range · difficulté 2

- Type : fonction · prérequis mobilisés : C03, C05 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Consigne de méthode non vérifiable par les tests (« avec une boucle for ») : math.factorial passe aussi. — Déclare C05 parmi les prérequis mobilisés, mais sa solution n'a aucune condition.

**Énoncé.** Écrire factorielle(n) qui renvoie n! = 1 × 2 × … × n avec une boucle for ; factorielle(0) vaut 1.

**Solution de référence.**

```python
def factorielle(n):
    produit = 1
    for i in range(2, n + 1):
        produit *= i
    return produit
```

**Tests** (4 assert).

```python
assert factorielle(0) == 1
assert factorielle(1) == 1
assert factorielle(5) == 120
assert factorielle(10) == 3628800
```

### EX-C07-03 — C07 Boucle for et range · difficulté 3

- Type : fonction · prérequis mobilisés : C03, C05 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Borne exclue (de 1 à n − 1) : source d'erreur fréquente, voulue ici ; problème classique, dont la solution est facile à trouver en ligne.

**Énoncé.** Écrire somme_multiples(n) qui renvoie la somme des entiers de 1 à n - 1 qui sont multiples de 3 ou de 5. Ex. somme_multiples(10) vaut 23 (3 + 5 + 6 + 9).

**Solution de référence.**

```python
def somme_multiples(n):
    total = 0
    for i in range(1, n):
        if i % 3 == 0 or i % 5 == 0:
            total += i
    return total
```

**Tests** (4 assert).

```python
assert somme_multiples(10) == 23
assert somme_multiples(1) == 0
assert somme_multiples(16) == 60
assert somme_multiples(1000) == 233168
```

### EX-C08-02 — C08 Chaînes de caractères · difficulté 1

- Type : fonction · prérequis mobilisés : C02, C07 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Choix à valider : y compte comme voyelle ; les voyelles accentuées (é, è, à) ne sont pas comptées.

**Énoncé.** Écrire compter_voyelles(texte) qui renvoie le nombre de voyelles (a, e, i, o, u, y), en minuscules comme en majuscules.

**Solution de référence.**

```python
def compter_voyelles(texte):
    total = 0
    for lettre in texte.lower():
        if lettre in "aeiouy":
            total += 1
    return total
```

**Tests** (5 assert).

```python
assert compter_voyelles("bonjour") == 3
assert compter_voyelles("PYTHON") == 2
assert compter_voyelles("rythme") == 2
assert compter_voyelles("") == 0
assert compter_voyelles("bcd") == 0
```

### EX-C08-03 — C08 Chaînes de caractères · difficulté 3

- Type : fonction · prérequis mobilisés : C02, C07 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Ignore espaces et majuscules, pas la ponctuation ni les accents ; la chaîne vide est un palindrome.

**Énoncé.** Écrire est_palindrome(texte) qui renvoie True si texte se lit de la même façon dans les deux sens, sans tenir compte des espaces ni des majuscules (ex. 'Esope reste ici et se repose').

**Solution de référence.**

```python
def est_palindrome(texte):
    lettres = texte.replace(" ", "").lower()
    return lettres == lettres[::-1]
```

**Tests** (6 assert).

```python
assert est_palindrome("kayak") is True
assert est_palindrome("Esope reste ici et se repose") is True
assert est_palindrome("A b a") is True
assert est_palindrome("") is True
assert est_palindrome("Python") is False
assert est_palindrome("ab") is False
```

### EX-C09-02 — C09 Listes · difficulté 1

- Type : fonction · prérequis mobilisés : C01, C07 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Consigne de méthode non vérifiable par les tests (« sans utiliser sum() »).

**Énoncé.** Écrire somme_liste(liste) qui renvoie la somme des nombres de la liste sans utiliser sum() ; la somme d'une liste vide vaut 0.

**Solution de référence.**

```python
def somme_liste(liste):
    total = 0
    for x in liste:
        total += x
    return total
```

**Tests** (4 assert).

```python
assert somme_liste([1, 2, 3]) == 6
assert somme_liste([]) == 0
assert somme_liste([-1, 1]) == 0
assert somme_liste([2.5, 0.5]) == 3.0
```

### EX-C09-03 — C09 Listes · difficulté 3

- Type : fonction · prérequis mobilisés : C01, C07 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : aucun relevé

**Énoncé.** Écrire sans_doublons(liste) qui renvoie une NOUVELLE liste sans doublons, dans l'ordre de première apparition ; la liste reçue ne doit pas être modifiée.

**Solution de référence.**

```python
def sans_doublons(liste):
    resultat = []
    for x in liste:
        if x not in resultat:
            resultat.append(x)
    return resultat
```

**Tests** (4 assert).

```python
assert sans_doublons([3, 1, 3, 2, 1]) == [3, 1, 2]
assert sans_doublons([]) == []
assert sans_doublons(["a", "a"]) == ["a"]
_origine = [1, 1, 2]
_resultat = sans_doublons(_origine)
assert _origine == [1, 1, 2] and _resultat == [1, 2] and _resultat is not _origine
```

### EX-C11-01 — C11 Dictionnaires · difficulté 1

- Type : fonction · prérequis mobilisés : C09 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : aucun relevé

**Énoncé.** Écrire age_de(annuaire, nom) qui renvoie l'âge associé à nom dans le dictionnaire annuaire (ex. {'Ada': 36}), ou None si le nom n'y figure pas.

**Solution de référence.**

```python
def age_de(annuaire, nom):
    return annuaire.get(nom)
```

**Tests** (3 assert).

```python
assert age_de({"Ada": 36, "Alan": 41}, "Ada") == 36
assert age_de({"Ada": 36}, "Grace") is None
assert age_de({}, "Ada") is None
```

### EX-C11-02 — C11 Dictionnaires · difficulté 2

- Type : fonction · prérequis mobilisés : C09, C07 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : « Séparés par des espaces » : split() et split(' ') diffèrent (espaces multiples, phrase vide) ; seul split() passe le test de la phrase vide. Ponctuation non traitée.

**Énoncé.** Écrire compter_mots(phrase) qui renvoie un dictionnaire {mot: nombre d'occurrences}. Les mots sont séparés par des espaces et comptés en minuscules.

**Solution de référence.**

```python
def compter_mots(phrase):
    compte = {}
    for mot in phrase.lower().split():
        compte[mot] = compte.get(mot, 0) + 1
    return compte
```

**Tests** (3 assert).

```python
assert compter_mots("le chat et le chien") == {"le": 2, "chat": 1, "et": 1, "chien": 1}
assert compter_mots("Le le") == {"le": 2}
assert compter_mots("") == {}
```

### EX-C11-03 — C11 Dictionnaires · difficulté 3

- Type : fonction · prérequis mobilisés : C09, C07 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : aucun relevé

**Énoncé.** Écrire inverser(dico) qui renvoie le dictionnaire inverse : à chaque valeur de dico, associer la liste triée des clés qui ont cette valeur. Ex. {'a': 1, 'b': 2, 'c': 1} -> {1: ['a', 'c'], 2: ['b']}.

**Solution de référence.**

```python
def inverser(dico):
    inverse = {}
    for cle, valeur in dico.items():
        inverse.setdefault(valeur, []).append(cle)
    for valeur in inverse:
        inverse[valeur].sort()
    return inverse
```

**Tests** (3 assert).

```python
assert inverser({"a": 1, "b": 2, "c": 1}) == {1: ["a", "c"], 2: ["b"]}
assert inverser({"z": 0, "y": 0}) == {0: ["y", "z"]}
assert inverser({}) == {}
```

### EX-C12-02 — C12 Fonctions : définition, appel, return · difficulté 1

- Type : fonction · prérequis mobilisés : C05 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Consigne de méthode non vérifiable par les tests (cube « en appelant carre »).

**Énoncé.** Écrire carre(x) qui renvoie le carré de x, puis cube(x) qui renvoie le cube de x en appelant carre.

**Solution de référence.**

```python
def carre(x):
    return x * x

def cube(x):
    return carre(x) * x
```

**Tests** (4 assert).

```python
assert carre(3) == 9
assert carre(0) == 0
assert cube(2) == 8
assert cube(-3) == -27
```

### EX-C12-03 — C12 Fonctions : définition, appel, return · difficulté 3

- Type : fonction · prérequis mobilisés : C05 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Même règle des années bissextiles que EX-C12-01 (années séculaires non rappelées) : redondance à garder ?

**Énoncé.** Écrire est_bissextile(annee), puis jours_dans_mois(mois, annee) qui renvoie le nombre de jours du mois (1 à 12) de cette année, en appelant est_bissextile pour février.

**Solution de référence.**

```python
def est_bissextile(annee):
    return annee % 4 == 0 and (annee % 100 != 0 or annee % 400 == 0)

def jours_dans_mois(mois, annee):
    if mois == 2:
        return 29 if est_bissextile(annee) else 28
    if mois in (4, 6, 9, 11):
        return 30
    return 31
```

**Tests** (7 assert).

```python
assert jours_dans_mois(2, 2024) == 29
assert jours_dans_mois(2, 1900) == 28
assert jours_dans_mois(2, 2000) == 29
assert jours_dans_mois(4, 2026) == 30
assert jours_dans_mois(1, 2023) == 31
assert jours_dans_mois(12, 2026) == 31
assert est_bissextile(2024) is True
```

### EX-C13-01 — C13 Paramètres et valeurs par défaut · difficulté 1

- Type : fonction · prérequis mobilisés : C12 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : aucun relevé

**Énoncé.** Écrire salutation(nom, formule='Bonjour') qui renvoie la chaîne '<formule>, <nom> !'. Ex. salutation('Ada') renvoie 'Bonjour, Ada !'.

**Solution de référence.**

```python
def salutation(nom, formule="Bonjour"):
    return formule + ", " + nom + " !"
```

**Tests** (3 assert).

```python
assert salutation("Ada") == "Bonjour, Ada !"
assert salutation("Alan", "Salut") == "Salut, Alan !"
assert salutation(formule="Bonsoir", nom="Grace") == "Bonsoir, Grace !"
```

### EX-C13-02 — C13 Paramètres et valeurs par défaut · difficulté 2

- Type : fonction · prérequis mobilisés : C12 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Arrondi avec round() sur des flottants : un cas limite (…,xx5) pourrait surprendre ; les cas testés n'en contiennent pas.

**Énoncé.** Écrire prix_final(prix, remise=0, tva=0.2) qui applique d'abord la remise (en pourcentage, ex. 10 pour 10 %) puis la TVA, et renvoie le résultat arrondi à 2 décimales.

**Solution de référence.**

```python
def prix_final(prix, remise=0, tva=0.2):
    return round(prix * (1 - remise / 100) * (1 + tva), 2)
```

**Tests** (4 assert).

```python
assert prix_final(100) == 120.0
assert prix_final(100, remise=10) == 108.0
assert prix_final(50, tva=0) == 50.0
assert prix_final(80, 25, 0.055) == 63.3
```

### EX-C13-03 — C13 Paramètres et valeurs par défaut · difficulté 3

- Type : fonction · prérequis mobilisés : C12, C09 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : L'énoncé décrit le piège de la valeur par défaut mutable : le garder (consigne guidée) ou le retirer (vraie difficulté 3) ?

**Énoncé.** Écrire ajouter(element, liste=None) qui ajoute element à la fin de liste et renvoie cette liste. Sans liste fournie, elle doit partir d'une liste vide NEUVE à chaque appel (piège : une valeur par défaut [] serait partagée entre les appels).

**Solution de référence.**

```python
def ajouter(element, liste=None):
    if liste is None:
        liste = []
    liste.append(element)
    return liste
```

**Tests** (4 assert).

```python
assert ajouter(1) == [1]
assert ajouter(2) == [2]
_ma_liste = [5]
assert ajouter(6, _ma_liste) is _ma_liste
assert _ma_liste == [5, 6]
```

### EX-C16-02 — C16 Traitement des erreurs (try / except) · difficulté 1

- Type : fonction · prérequis mobilisés : C05, C12 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Consigne de méthode non vérifiable par les tests (« avec try / except ») : un if b == 0 passe aussi.

**Énoncé.** Écrire division_sure(a, b) qui renvoie a / b, ou None si b vaut zéro, en interceptant l'erreur ZeroDivisionError avec try / except.

**Solution de référence.**

```python
def division_sure(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return None
```

**Tests** (3 assert).

```python
assert division_sure(6, 3) == 2.0
assert division_sure(0, 5) == 0.0
assert division_sure(1, 0) is None
```

### EX-C16-03 — C16 Traitement des erreurs (try / except) · difficulté 3

- Type : fonction · prérequis mobilisés : C05, C12, C09 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : float('nan') et float('inf') sont acceptés comme nombres (choix non précisé).

**Énoncé.** Écrire moyenne_valide(textes) qui reçoit une liste de chaînes, ignore celles qui ne représentent pas un nombre, et renvoie la moyenne des autres. Si aucune n'est valide, elle lève ValueError avec le message 'aucune valeur'.

**Solution de référence.**

```python
def moyenne_valide(textes):
    nombres = []
    for t in textes:
        try:
            nombres.append(float(t))
        except ValueError:
            pass
    if not nombres:
        raise ValueError("aucune valeur")
    return sum(nombres) / len(nombres)
```

**Tests** (3 assert).

```python
assert moyenne_valide(["10", "abc", "20"]) == 15.0
assert moyenne_valide(["1.5", "2.5"]) == 2.0
try:
    moyenne_valide(["x", ""])
except ValueError as _e:
    assert str(_e) == "aucune valeur"
else:
    raise AssertionError("ValueError attendue quand aucune valeur n'est valide")
```

### EX-C19-01 — C19 Décomposition de problèmes · difficulté 1

- Type : fonction · prérequis mobilisés : C12, C09 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Difficulté 1 discutable : deux fonctions et un test de primalité. — La solution de référence utilise une compréhension de liste (C17, hors noyau).

**Énoncé.** Écrire est_premier(n), puis premiers_jusqua(n) qui renvoie la liste des nombres premiers inférieurs ou égaux à n, en appelant est_premier.

**Solution de référence.**

```python
def est_premier(n):
    if n < 2:
        return False
    for d in range(2, int(n ** 0.5) + 1):
        if n % d == 0:
            return False
    return True

def premiers_jusqua(n):
    return [k for k in range(2, n + 1) if est_premier(k)]
```

**Tests** (7 assert).

```python
assert est_premier(1) is False
assert est_premier(2) is True
assert est_premier(97) is True
assert est_premier(91) is False
assert premiers_jusqua(10) == [2, 3, 5, 7]
assert premiers_jusqua(1) == []
assert premiers_jusqua(2) == [2]
```

### EX-C19-02 — C19 Décomposition de problèmes · difficulté 2

- Type : fonction · prérequis mobilisés : C12, C13, C09 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Consigne de méthode non vérifiable par les tests (« une petite fonction par calcul »).

**Énoncé.** Écrire statistiques(notes) qui renvoie le dictionnaire {'min': …, 'max': …, 'moyenne': …} d'une liste non vide de notes, la moyenne étant arrondie à 2 décimales. Écrivez une petite fonction par calcul, appelée par statistiques.

**Solution de référence.**

```python
def plus_petite(notes):
    m = notes[0]
    for n in notes:
        if n < m:
            m = n
    return m

def plus_grande(notes):
    m = notes[0]
    for n in notes:
        if n > m:
            m = n
    return m

def moyenne(notes):
    return round(sum(notes) / len(notes), 2)

def statistiques(notes):
    return {"min": plus_petite(notes), "max": plus_grande(notes), "moyenne": moyenne(notes)}
```

**Tests** (3 assert).

```python
assert statistiques([12, 8, 15]) == {"min": 8, "max": 15, "moyenne": 11.67}
assert statistiques([10]) == {"min": 10, "max": 10, "moyenne": 10.0}
assert statistiques([-1, 1]) == {"min": -1, "max": 1, "moyenne": 0.0}
```

### EX-C19-03 — C19 Décomposition de problèmes · difficulté 3

- Type : fonction · prérequis mobilisés : C12, C13, C08 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : aucun relevé

**Énoncé.** Chiffre de César : écrire chiffrer(texte, decalage) qui décale chaque lettre minuscule a–z de decalage positions dans l'alphabet (après z on repart à a) et laisse les autres caractères inchangés ; puis dechiffrer(texte, decalage) qui annule ce chiffrement en appelant chiffrer.

**Solution de référence.**

```python
def decaler_lettre(lettre, decalage):
    if "a" <= lettre <= "z":
        return chr((ord(lettre) - ord("a") + decalage) % 26 + ord("a"))
    return lettre

def chiffrer(texte, decalage):
    return "".join(decaler_lettre(c, decalage) for c in texte)

def dechiffrer(texte, decalage):
    return chiffrer(texte, -decalage)
```

**Tests** (6 assert).

```python
assert chiffrer("abc", 1) == "bcd"
assert chiffrer("xyz", 3) == "abc"
assert chiffrer("bonjour, ada !", 13) == "obawbhe, nqn !"
assert chiffrer("ABC", 2) == "ABC"
assert dechiffrer(chiffrer("python", 7), 7) == "python"
assert dechiffrer("bcd", 1) == "abc"
```

### EX-C20-01 — C20 Tests simples (assert) · difficulté 1

- Type : fonction · prérequis mobilisés : C12 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Format nouveau : la fonction de test reçoit la fonction à tester en paramètre (fonction passée en argument, notion absente du référentiel). Les tests vérifient qu'elle rejette des versions fausses.

**Énoncé.** Écrire tester_carre(f) qui vérifie avec trois assert qu'une fonction f calcule bien le carré : f(0) vaut 0, f(3) vaut 9 et f(-2) vaut 4. Elle ne renvoie rien ; une fonction fausse doit faire échouer un assert.

**Solution de référence.**

```python
def tester_carre(f):
    assert f(0) == 0
    assert f(3) == 9
    assert f(-2) == 4
```

**Tests** (0 assert).

```python
tester_carre(lambda x: x * x)
for _fausse in (lambda x: 2 * x, lambda x: x * abs(x), lambda x: x * x + 1):
    try:
        tester_carre(_fausse)
    except AssertionError:
        continue
    raise AssertionError("tester_carre laisse passer une fonction fausse")
```

### EX-C20-02 — C20 Tests simples (assert) · difficulté 2

- Type : fonction · prérequis mobilisés : C12, C09 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Même format que EX-C20-01 ; le cas [] -> None est imposé.

**Énoncé.** Écrire tester_maximum(f) qui vérifie avec des assert qu'une fonction f(liste) renvoie le plus grand élément, au moins sur ces cas : [3, 9, 2] -> 9 ; [-5, -1, -7] -> -1 ; [4] -> 4 ; [] -> None.

**Solution de référence.**

```python
def tester_maximum(f):
    assert f([3, 9, 2]) == 9
    assert f([-5, -1, -7]) == -1
    assert f([4]) == 4
    assert f([]) is None
```

**Tests** (0 assert).

```python
tester_maximum(lambda l: max(l) if l else None)
for _fausse in (lambda l: l[0] if l else None, lambda l: max(l + [0]) if l else None, lambda l: max(l), lambda l: max(l) if l else 0):
    try:
        tester_maximum(_fausse)
    except Exception:
        continue
    raise AssertionError("tester_maximum laisse passer une fonction fausse")
```

### EX-C20-03 — C20 Tests simples (assert) · difficulté 3

- Type : fonction · prérequis mobilisés : C12, C19, C09 · statut : a_valider · aides : rappel, indice, correction
- Solution de référence qui passe ses tests : oui
- Points d'attention : Même format que EX-C20-01 ; la fonction de test doit aussi vérifier que la liste reçue n'est pas modifiée.

**Énoncé.** Écrire tester_tri(f) qui vérifie avec des assert qu'une fonction f(liste) renvoie une NOUVELLE liste triée par ordre croissant, sans modifier la liste reçue. Prévoyez au moins : une liste vide, une liste déjà triée, une liste à l'envers, une liste avec doublons.

**Solution de référence.**

```python
def tester_tri(f):
    assert f([]) == []
    assert f([1, 2, 3]) == [1, 2, 3]
    assert f([3, 2, 1]) == [1, 2, 3]
    assert f([2, 1, 2]) == [1, 2, 2]
    origine = [3, 1, 2]
    resultat = f(origine)
    assert resultat == [1, 2, 3]
    assert origine == [3, 1, 2]
```

**Tests** (0 assert).

```python
tester_tri(lambda l: sorted(l))
def _en_place(l):
    l.sort()
    return l
for _fausse in (lambda l: list(l), lambda l: sorted(set(l)), _en_place, lambda l: sorted(l, reverse=True)):
    try:
        tester_tri(_fausse)
    except Exception:
        continue
    raise AssertionError("tester_tri laisse passer une fonction de tri fausse")
```
