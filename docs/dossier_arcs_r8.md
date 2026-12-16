# Dossier par arc du graphe de prérequis — revue R8

> Fichier généré par `backend/scripts/generer_dossier_arcs_r8.py` (S8, étape A2) ; ne pas l'éditer à la main.
> Les décisions s'inscrivent dans `docs/grille_relecture_arcs_r8.csv`, colonnes `decision_encadrant`, `motif`, `date_decision`.

## Objet

L'expertise S7 (Q5) demande un dossier par arc avant toute décision R8. Ce document le fournit pour les 32 arcs de `backend/domain_model/prerequis.yaml` : 22 obligatoires, 8 recommandés, 2 d'approfondissement. Tous ont le statut « propose » : aucun n'a été validé, donc aucun ne bloque dans le démonstrateur (état livré).

Les exemples, contre-exemples et remarques sont du binôme. Pour les 22 arcs obligatoires, ils reprennent la grille de S5 (`docs/grille_relecture_arcs.csv`, inchangée car son empreinte est archivée). Une remarque n'est pas une décision.

## Comment décider

| Valeur de `decision_encadrant` | Effet quand la décision est appliquée |
|---|---|
| `obligatoire` | arc « obligatoire » validé : bloque l'accès à la cible tant que la source n'est pas maîtrisée |
| `recommandé` | arc « recommandee » validé : influence le score de P2, ne bloque jamais |
| `approfondissement` | arc « approfondissement » validé : influence le score de P2, ne bloque jamais |
| `rejet` | arc retiré du graphe |
| (vide) | arc non examiné : inchangé, statut « propose » |

Les décisions ne modifient pas `prerequis.yaml` d'elles-mêmes : le binôme les reporte ensuite, en citant la grille dans `docs/journal_decisions.md`. Avant ce report, le test `backend/tests/test_revue_r8.py` applique la grille à une copie du graphe et vérifie : graphe acyclique ; chaque compétence du noyau accessible ; chaque chemin réalisable avec les exercices disponibles ; repli défini quand aucun exercice n'est accessible. Commande : `cd backend && python -m pytest -q tests/test_revue_r8.py`.

Priorité : 1 = cible du noyau de niveau 1 ou 2 (12 arcs) ; 2 = autre cible du noyau (11) ; 3 = cible hors noyau (9). Règle de S5 étendue aux 32 arcs ; à priorité égale, les arcs obligatoires viennent d'abord, car ce sont les seuls qui peuvent bloquer.

## Vue d'ensemble

| Priorité | Arc | Type actuel | Effet actuel du type | Exercices de la cible qui mobilisent la source |
|---|---|---|---|---|
| 1 | C01 -> C02 | obligatoire | bloque l'accès à la cible une fois validé | 3/3 EX-C02-01 EX-C02-02 EX-C02-03 |
| 1 | C01 -> C04 | obligatoire | bloque l'accès à la cible une fois validé | 3/3 EX-C04-01 EX-C04-02 EX-C04-03 |
| 1 | C01 -> C09 | obligatoire | bloque l'accès à la cible une fois validé | 3/3 EX-C09-01 EX-C09-02 EX-C09-03 |
| 1 | C02 -> C03 | obligatoire | bloque l'accès à la cible une fois validé | 3/3 EX-C03-01 EX-C03-02 EX-C03-03 |
| 1 | C02 -> C08 | obligatoire | bloque l'accès à la cible une fois validé | 3/3 EX-C08-01 EX-C08-02 EX-C08-03 |
| 1 | C03 -> C05 | obligatoire | bloque l'accès à la cible une fois validé | 3/3 EX-C05-01 EX-C05-02 EX-C05-03 |
| 1 | C03 -> C07 | obligatoire | bloque l'accès à la cible une fois validé | 3/3 EX-C07-01 EX-C07-02 EX-C07-03 |
| 1 | C05 -> C06 | obligatoire | bloque l'accès à la cible une fois validé | 3/3 EX-C06-01 EX-C06-02 EX-C06-03 |
| 1 | C02 -> C04 | recommandee | influence le score de P2, ne bloque jamais | 3/3 EX-C04-01 EX-C04-02 EX-C04-03 |
| 1 | C05 -> C07 | recommandee | influence le score de P2, ne bloque jamais | 2/3 EX-C07-02 EX-C07-03 |
| 1 | C07 -> C08 | recommandee | influence le score de P2, ne bloque jamais | 2/3 EX-C08-02 EX-C08-03 |
| 1 | C07 -> C09 | recommandee | influence le score de P2, ne bloque jamais | 3/3 EX-C09-01 EX-C09-02 EX-C09-03 |
| 2 | C05 -> C12 | obligatoire | bloque l'accès à la cible une fois validé | 3/3 EX-C12-01 EX-C12-02 EX-C12-03 |
| 2 | C05 -> C16 | obligatoire | bloque l'accès à la cible une fois validé | 3/3 EX-C16-01 EX-C16-02 EX-C16-03 |
| 2 | C09 -> C11 | obligatoire | bloque l'accès à la cible une fois validé | 3/3 EX-C11-01 EX-C11-02 EX-C11-03 |
| 2 | C12 -> C13 | obligatoire | bloque l'accès à la cible une fois validé | 3/3 EX-C13-01 EX-C13-02 EX-C13-03 |
| 2 | C12 -> C19 | obligatoire | bloque l'accès à la cible une fois validé | 3/3 EX-C19-01 EX-C19-02 EX-C19-03 |
| 2 | C12 -> C20 | obligatoire | bloque l'accès à la cible une fois validé | 3/3 EX-C20-01 EX-C20-02 EX-C20-03 |
| 2 | C07 -> C11 | recommandee | influence le score de P2, ne bloque jamais | 2/3 EX-C11-02 EX-C11-03 |
| 2 | C12 -> C16 | recommandee | influence le score de P2, ne bloque jamais | 2/3 EX-C16-02 EX-C16-03 |
| 2 | C13 -> C19 | recommandee | influence le score de P2, ne bloque jamais | 2/3 EX-C19-02 EX-C19-03 |
| 2 | C09 -> C19 | approfondissement | influence le score de P2, ne bloque jamais | 2/3 EX-C19-01 EX-C19-02 |
| 2 | C19 -> C20 | approfondissement | influence le score de P2, ne bloque jamais | 1/3 EX-C20-03 |
| 3 | C05 -> C15 | obligatoire | bloque l'accès à la cible une fois validé | 0/0  |
| 3 | C07 -> C17 | obligatoire | bloque l'accès à la cible une fois validé | 0/0  |
| 3 | C07 -> C18 | obligatoire | bloque l'accès à la cible une fois validé | 0/0  |
| 3 | C08 -> C18 | obligatoire | bloque l'accès à la cible une fois validé | 0/0  |
| 3 | C09 -> C10 | obligatoire | bloque l'accès à la cible une fois validé | 0/0  |
| 3 | C09 -> C17 | obligatoire | bloque l'accès à la cible une fois validé | 0/0  |
| 3 | C12 -> C14 | obligatoire | bloque l'accès à la cible une fois validé | 0/0  |
| 3 | C13 -> C15 | obligatoire | bloque l'accès à la cible une fois validé | 0/0  |
| 3 | C16 -> C18 | recommandee | influence le score de P2, ne bloque jamais | 0/0  |

## Dossier arc par arc

### 1. C01 -> C02 — C01 Variables et affectation → C02 Types de base (int, float, str, bool)

- **Priorité** : 1
- **Objectif de la cible** : Identifier le type d'une valeur et effectuer des conversions explicites.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Un type se manipule à travers une variable.
- **Exemple de tâche qui nécessite le prérequis** : Expliquer pourquoi x = '3' puis x + 1 échoue suppose de manipuler la variable x.
- **Contre-exemple éventuel** : type(3) ou int('3') se pratiquent sans aucune variable.
- **Remarque du binôme** : Proposition S5 : Discutable : nécessaire pour les conversions sur des valeurs saisies, pas pour identifier un type.
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C02-01 EX-C02-02 EX-C02-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 2. C01 -> C04 — C01 Variables et affectation → C04 Entrées / sorties (input, print)

- **Priorité** : 1
- **Objectif de la cible** : Lire une saisie utilisateur et afficher un résultat formaté.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : input() renvoie une valeur à stocker.
- **Exemple de tâche qui nécessite le prérequis** : nom = input() stocke la saisie dans une variable.
- **Contre-exemple éventuel** : print('Bonjour') ne demande aucune variable.
- **Remarque du binôme** : Proposition S5 : Maintenir pour input ; print seul est possible avant C01.
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C04-01 EX-C04-02 EX-C04-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 3. C01 -> C09 — C01 Variables et affectation → C09 Listes

- **Priorité** : 1
- **Objectif de la cible** : Créer, modifier et parcourir des listes.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Une liste est stockée dans une variable.
- **Exemple de tâche qui nécessite le prérequis** : notes = [12, 15] puis notes.append(9) modifie une variable.
- **Contre-exemple éventuel** : [1, 2, 3][0] s'évalue sans variable, mais l'usage réel en exige une.
- **Remarque du binôme** : Proposition S5 : Maintenir.
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C09-01 EX-C09-02 EX-C09-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 4. C02 -> C03 — C02 Types de base (int, float, str, bool) → C03 Expressions et opérateurs

- **Priorité** : 1
- **Objectif de la cible** : Évaluer des expressions arithmétiques, de comparaison et logiques.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Le résultat d'un opérateur dépend du type des opérandes.
- **Exemple de tâche qui nécessite le prérequis** : 7 / 2 donne 3.5 et 7 // 2 donne 3 : le résultat dépend du type.
- **Contre-exemple éventuel** : 2 + 3 * 4 se calcule sans connaître la notion de type.
- **Remarque du binôme** : Proposition S5 : Maintenir : la priorité seule n'en dépend pas, mais / et // et les erreurs de type, si.
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C03-01 EX-C03-02 EX-C03-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 5. C02 -> C08 — C02 Types de base (int, float, str, bool) → C08 Chaînes de caractères

- **Priorité** : 1
- **Objectif de la cible** : Indexer, découper et transformer des chaînes.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Le type str est introduit en C02.
- **Exemple de tâche qui nécessite le prérequis** : Indexer s[0] suppose de savoir que s est une chaîne.
- **Contre-exemple éventuel** : Aucun.
- **Remarque du binôme** : Proposition S5 : Maintenir.
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C08-01 EX-C08-02 EX-C08-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 6. C03 -> C05 — C03 Expressions et opérateurs → C05 Structures conditionnelles

- **Priorité** : 1
- **Objectif de la cible** : Exécuter un bloc selon une condition (if / elif / else).
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Une condition est une expression booléenne.
- **Exemple de tâche qui nécessite le prérequis** : if age >= 18 évalue une comparaison.
- **Contre-exemple éventuel** : Aucun : toute condition est une expression booléenne.
- **Remarque du binôme** : Proposition S5 : Maintenir.
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C05-01 EX-C05-02 EX-C05-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 7. C03 -> C07 — C03 Expressions et opérateurs → C07 Boucle for et range

- **Priorité** : 1
- **Objectif de la cible** : Itérer sur une séquence ou un intervalle d'entiers.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Accumulation et bornes de range sont des expressions.
- **Exemple de tâche qui nécessite le prérequis** : total = total + i accumule une expression dans la boucle.
- **Contre-exemple éventuel** : for c in 'abc': print(c) n'utilise aucune expression arithmétique.
- **Remarque du binôme** : Proposition S5 : Discutable : nécessaire pour l'accumulation et range(a, b), pas pour un parcours simple.
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C07-01 EX-C07-02 EX-C07-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 8. C05 -> C06 — C05 Structures conditionnelles → C06 Boucle while

- **Priorité** : 1
- **Objectif de la cible** : Répéter un bloc tant qu'une condition est vraie.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : La condition d'arrêt du while est une condition.
- **Exemple de tâche qui nécessite le prérequis** : while n > 0 répète tant que la condition est vraie.
- **Contre-exemple éventuel** : Aucun.
- **Remarque du binôme** : Proposition S5 : Maintenir.
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C06-01 EX-C06-02 EX-C06-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 9. C02 -> C04 — C02 Types de base (int, float, str, bool) → C04 Entrées / sorties (input, print)

- **Priorité** : 1
- **Objectif de la cible** : Lire une saisie utilisateur et afficher un résultat formaté.
- **Type actuel** : recommandee (statut propose)
- **Justification actuelle** : Conversion de la saisie (int(input())) ; non indispensable pour print.
- **Exemple de tâche qui nécessite le prérequis** : EX-C04-02 : int(input('Votre âge ? ')) + 1 convertit la saisie, qui est une chaîne.
- **Contre-exemple éventuel** : EX-C04-01 : print('Bonjour, ' + prenom + ' !') affiche sans aucune conversion.
- **Remarque du binôme** : Les 3 exercices de C04 déclarent C02 parmi les prérequis mobilisés ; EX-C04-03 suppose en plus le formatage {:.2f} (question « prérequis de C04 » de l'expertise S7).
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C04-01 EX-C04-02 EX-C04-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 10. C05 -> C07 — C05 Structures conditionnelles → C07 Boucle for et range

- **Priorité** : 1
- **Objectif de la cible** : Itérer sur une séquence ou un intervalle d'entiers.
- **Type actuel** : recommandee (statut propose)
- **Justification actuelle** : Les boucles for utiles contiennent souvent un if ; non strictement nécessaire.
- **Exemple de tâche qui nécessite le prérequis** : EX-C07-03 : somme des multiples de 3 ou de 5 : un if dans la boucle.
- **Contre-exemple éventuel** : EX-C07-02 : factorielle par une boucle for sans aucun if.
- **Remarque du binôme** : EX-C07-02 déclare pourtant C05 parmi ses prérequis mobilisés alors que sa solution n'a pas de condition.
- **Exercices de la cible qui déclarent la source** : 2/3 EX-C07-02 EX-C07-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 11. C07 -> C08 — C07 Boucle for et range → C08 Chaînes de caractères

- **Priorité** : 1
- **Objectif de la cible** : Indexer, découper et transformer des chaînes.
- **Type actuel** : recommandee (statut propose)
- **Justification actuelle** : Révisé suite à l'expertise (3.3) : parcourir une chaîne est utile mais pas nécessaire pour l'indexer.
- **Exemple de tâche qui nécessite le prérequis** : EX-C08-02 : compter les voyelles en parcourant la chaîne avec for.
- **Contre-exemple éventuel** : s[0], s[-1] et s[1:3] s'écrivent sans boucle.
- **Remarque du binôme** : Type déjà révisé (obligatoire -> recommandé) après l'expertise S1 (§3.3).
- **Exercices de la cible qui déclarent la source** : 2/3 EX-C08-02 EX-C08-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 12. C07 -> C09 — C07 Boucle for et range → C09 Listes

- **Priorité** : 1
- **Objectif de la cible** : Créer, modifier et parcourir des listes.
- **Type actuel** : recommandee (statut propose)
- **Justification actuelle** : Révisé suite à l'expertise (3.3) : le parcours par for est conseillé, pas indispensable.
- **Exemple de tâche qui nécessite le prérequis** : EX-C09-02 : somme d'une liste sans sum(), par une boucle for.
- **Contre-exemple éventuel** : notes.append(9) ou notes[0] ne demandent aucune boucle.
- **Remarque du binôme** : Type déjà révisé (obligatoire -> recommandé) après l'expertise S1 (§3.3).
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C09-01 EX-C09-02 EX-C09-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 13. C05 -> C12 — C05 Structures conditionnelles → C12 Fonctions : définition, appel, return

- **Priorité** : 2
- **Objectif de la cible** : Définir une fonction, l'appeler et retourner une valeur.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Le corps d'une fonction non triviale contient des branchements.
- **Exemple de tâche qui nécessite le prérequis** : Une fonction utile contient souvent un if (valeur absolue, signe).
- **Contre-exemple éventuel** : def carre(x): return x * x n'a aucun branchement.
- **Remarque du binôme** : Proposition S5 : Discutable : utile pour des exercices réalistes, pas pour définir une fonction.
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C12-01 EX-C12-02 EX-C12-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 14. C05 -> C16 — C05 Structures conditionnelles → C16 Traitement des erreurs (try / except)

- **Priorité** : 2
- **Objectif de la cible** : Intercepter et traiter une exception.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Raisonner sur un flot d'exécution alternatif.
- **Exemple de tâche qui nécessite le prérequis** : try / except crée un flot d'exécution alternatif, comme if / else.
- **Contre-exemple éventuel** : int('abc') dans un try se comprend sans avoir pratiqué if.
- **Remarque du binôme** : Proposition S5 : Discutable : analogie didactique plutôt que dépendance.
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C16-01 EX-C16-02 EX-C16-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 15. C09 -> C11 — C09 Listes → C11 Dictionnaires

- **Priorité** : 2
- **Objectif de la cible** : Associer des clés à des valeurs et les parcourir.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Notion de collection et d'accès par indice/clé.
- **Exemple de tâche qui nécessite le prérequis** : Accès par indice puis par clé, ajout d'éléments à une collection.
- **Contre-exemple éventuel** : Un dictionnaire {'a': 1} se lit sans avoir vu les listes.
- **Remarque du binôme** : Proposition S5 : Discutable : l'ordre de cours est habituel, la dépendance conceptuelle est faible.
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C11-01 EX-C11-02 EX-C11-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 16. C12 -> C13 — C12 Fonctions : définition, appel, return → C13 Paramètres et valeurs par défaut

- **Priorité** : 2
- **Objectif de la cible** : Utiliser paramètres positionnels, nommés et par défaut.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Les paramètres prolongent la définition de fonction.
- **Exemple de tâche qui nécessite le prérequis** : Les valeurs par défaut prolongent la définition d'une fonction.
- **Contre-exemple éventuel** : Aucun.
- **Remarque du binôme** : Proposition S5 : Maintenir.
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C13-01 EX-C13-02 EX-C13-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 17. C12 -> C19 — C12 Fonctions : définition, appel, return → C19 Décomposition de problèmes

- **Priorité** : 2
- **Objectif de la cible** : Découper un problème en sous-fonctions testables.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Décomposer = écrire plusieurs fonctions.
- **Exemple de tâche qui nécessite le prérequis** : Décomposer un problème revient à écrire plusieurs fonctions.
- **Contre-exemple éventuel** : Aucun.
- **Remarque du binôme** : Proposition S5 : Maintenir.
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C19-01 EX-C19-02 EX-C19-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 18. C12 -> C20 — C12 Fonctions : définition, appel, return → C20 Tests simples (assert)

- **Priorité** : 2
- **Objectif de la cible** : Vérifier le comportement d'une fonction avec assert.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : On teste le résultat d'une fonction.
- **Exemple de tâche qui nécessite le prérequis** : assert f(2) == 4 teste le résultat d'une fonction.
- **Contre-exemple éventuel** : assert 2 + 2 == 4 s'écrit sans fonction, mais n'a pas d'intérêt pédagogique.
- **Remarque du binôme** : Proposition S5 : Maintenir.
- **Exercices de la cible qui déclarent la source** : 3/3 EX-C20-01 EX-C20-02 EX-C20-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 19. C07 -> C11 — C07 Boucle for et range → C11 Dictionnaires

- **Priorité** : 2
- **Objectif de la cible** : Associer des clés à des valeurs et les parcourir.
- **Type actuel** : recommandee (statut propose)
- **Justification actuelle** : Parcours des clés ; utile pour le comptage.
- **Exemple de tâche qui nécessite le prérequis** : EX-C11-02 : compter les mots d'une phrase en les parcourant.
- **Contre-exemple éventuel** : EX-C11-01 : annuaire.get(nom), simple accès par clé, sans boucle.
- **Remarque du binôme** : Deux des trois exercices de C11 déclarent C07.
- **Exercices de la cible qui déclarent la source** : 2/3 EX-C11-02 EX-C11-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 20. C12 -> C16 — C12 Fonctions : définition, appel, return → C16 Traitement des erreurs (try / except)

- **Priorité** : 2
- **Objectif de la cible** : Intercepter et traiter une exception.
- **Type actuel** : recommandee (statut propose)
- **Justification actuelle** : Les exceptions sont souvent levées dans une fonction ; non indispensable.
- **Exemple de tâche qui nécessite le prérequis** : EX-C16-02 : division_sure(a, b) intercepte l'erreur dans une fonction.
- **Contre-exemple éventuel** : try: n = int(texte) / except ValueError: n = 0, au niveau du module, sans fonction.
- **Remarque du binôme** : Les deux exercices de C16 de la banque v1 sont des fonctions et déclarent C12.
- **Exercices de la cible qui déclarent la source** : 2/3 EX-C16-02 EX-C16-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 21. C13 -> C19 — C13 Paramètres et valeurs par défaut → C19 Décomposition de problèmes

- **Priorité** : 2
- **Objectif de la cible** : Découper un problème en sous-fonctions testables.
- **Type actuel** : recommandee (statut propose)
- **Justification actuelle** : Composer des fonctions paramétrées.
- **Exemple de tâche qui nécessite le prérequis** : EX-C19-03 : chiffrer(texte, decalage) compose des fonctions à deux paramètres.
- **Contre-exemple éventuel** : EX-C19-01 : est_premier(n) et premiers_jusqua(n) n'ont qu'un paramètre chacune.
- **Remarque du binôme** : EX-C19-02 et EX-C19-03 déclarent C13.
- **Exercices de la cible qui déclarent la source** : 2/3 EX-C19-02 EX-C19-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 22. C09 -> C19 — C09 Listes → C19 Décomposition de problèmes

- **Priorité** : 2
- **Objectif de la cible** : Découper un problème en sous-fonctions testables.
- **Type actuel** : approfondissement (statut propose)
- **Justification actuelle** : Les problèmes de synthèse manipulent souvent des listes.
- **Exemple de tâche qui nécessite le prérequis** : EX-C19-01 : premiers_jusqua(n) renvoie une liste.
- **Contre-exemple éventuel** : Décomposer le calcul d'un prix TTC en fonctions, sans liste.
- **Remarque du binôme** : Deux des trois exercices de C19 déclarent C09.
- **Exercices de la cible qui déclarent la source** : 2/3 EX-C19-01 EX-C19-02
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 23. C19 -> C20 — C19 Décomposition de problèmes → C20 Tests simples (assert)

- **Priorité** : 2
- **Objectif de la cible** : Vérifier le comportement d'une fonction avec assert.
- **Type actuel** : approfondissement (statut propose)
- **Justification actuelle** : Tester chaque sous-fonction consolide la décomposition.
- **Exemple de tâche qui nécessite le prérequis** : EX-C20-03 : tester_tri suppose d'isoler la fonction à tester (prérequis mobilisés : C19).
- **Contre-exemple éventuel** : EX-C20-01 : tester_carre vérifie une seule fonction, sans décomposition.
- **Remarque du binôme** : Le format des exercices de C20 (fonction de test qui reçoit la fonction à tester) est une question ouverte de l'expertise S7.
- **Exercices de la cible qui déclarent la source** : 1/3 EX-C20-03
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 24. C05 -> C15 — C05 Structures conditionnelles → C15 Récursivité élémentaire

- **Priorité** : 3
- **Objectif de la cible** : Écrire une fonction qui s'appelle elle-même avec un cas de base.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Le cas de base est un test conditionnel.
- **Exemple de tâche qui nécessite le prérequis** : Le cas de base if n == 0 est un test.
- **Contre-exemple éventuel** : Aucun.
- **Remarque du binôme** : Proposition S5 : Hors noyau ; maintenir.
- **Exercices de la cible qui déclarent la source** : 0/0 
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 25. C07 -> C17 — C07 Boucle for et range → C17 Compréhensions de listes

- **Priorité** : 3
- **Objectif de la cible** : Construire une liste par compréhension avec filtre.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : La compréhension est une réécriture d'une boucle for.
- **Exemple de tâche qui nécessite le prérequis** : [x * 2 for x in t] réécrit une boucle for.
- **Contre-exemple éventuel** : Aucun.
- **Remarque du binôme** : Proposition S5 : Hors noyau ; maintenir.
- **Exercices de la cible qui déclarent la source** : 0/0 
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 26. C07 -> C18 — C07 Boucle for et range → C18 Fichiers texte

- **Priorité** : 3
- **Objectif de la cible** : Lire et écrire un fichier texte avec with open.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Lecture ligne par ligne via for.
- **Exemple de tâche qui nécessite le prérequis** : for ligne in f lit un fichier ligne par ligne.
- **Contre-exemple éventuel** : f.read() lit tout le fichier sans boucle.
- **Remarque du binôme** : Proposition S5 : Hors noyau ; discutable.
- **Exercices de la cible qui déclarent la source** : 0/0 
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 27. C08 -> C18 — C08 Chaînes de caractères → C18 Fichiers texte

- **Priorité** : 3
- **Objectif de la cible** : Lire et écrire un fichier texte avec with open.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Le contenu d'un fichier texte est manipulé en str.
- **Exemple de tâche qui nécessite le prérequis** : Le contenu lu dans un fichier est une chaîne (strip, split).
- **Contre-exemple éventuel** : Aucun.
- **Remarque du binôme** : Proposition S5 : Hors noyau ; maintenir.
- **Exercices de la cible qui déclarent la source** : 0/0 
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 28. C09 -> C10 — C09 Listes → C10 Tuples

- **Priorité** : 3
- **Objectif de la cible** : Utiliser des séquences immuables et le dépaquetage.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Le tuple se définit par contraste avec la liste.
- **Exemple de tâche qui nécessite le prérequis** : Définir un tuple par contraste avec une liste modifiable.
- **Contre-exemple éventuel** : Un tuple (1, 2) peut être présenté seul.
- **Remarque du binôme** : Proposition S5 : Hors noyau : à arbitrer en seconde phase.
- **Exercices de la cible qui déclarent la source** : 0/0 
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 29. C09 -> C17 — C09 Listes → C17 Compréhensions de listes

- **Priorité** : 3
- **Objectif de la cible** : Construire une liste par compréhension avec filtre.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : Une compréhension produit une liste.
- **Exemple de tâche qui nécessite le prérequis** : Une compréhension produit une liste.
- **Contre-exemple éventuel** : Aucun.
- **Remarque du binôme** : Proposition S5 : Hors noyau ; maintenir.
- **Exercices de la cible qui déclarent la source** : 0/0 
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 30. C12 -> C14 — C12 Fonctions : définition, appel, return → C14 Portée des variables

- **Priorité** : 3
- **Objectif de la cible** : Distinguer variables locales et globales.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : La portée locale n'existe qu'à l'intérieur d'une fonction.
- **Exemple de tâche qui nécessite le prérequis** : La portée locale n'existe qu'à l'intérieur d'une fonction.
- **Contre-exemple éventuel** : Aucun.
- **Remarque du binôme** : Proposition S5 : Hors noyau ; maintenir.
- **Exercices de la cible qui déclarent la source** : 0/0 
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 31. C13 -> C15 — C13 Paramètres et valeurs par défaut → C15 Récursivité élémentaire

- **Priorité** : 3
- **Objectif de la cible** : Écrire une fonction qui s'appelle elle-même avec un cas de base.
- **Type actuel** : obligatoire (statut propose)
- **Justification actuelle** : La récursion passe un paramètre modifié à chaque appel.
- **Exemple de tâche qui nécessite le prérequis** : fact(n - 1) passe un argument modifié à chaque appel.
- **Contre-exemple éventuel** : Un seul paramètre suffit : les valeurs par défaut ne sont pas nécessaires.
- **Remarque du binôme** : Proposition S5 : Hors noyau ; à requalifier en C12 -> C15.
- **Exercices de la cible qui déclarent la source** : 0/0 
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

### 32. C16 -> C18 — C16 Traitement des erreurs (try / except) → C18 Fichiers texte

- **Priorité** : 3
- **Objectif de la cible** : Lire et écrire un fichier texte avec with open.
- **Type actuel** : recommandee (statut propose)
- **Justification actuelle** : Gestion de FileNotFoundError.
- **Exemple de tâche qui nécessite le prérequis** : with open('absent.txt') lève FileNotFoundError, qu'il faut intercepter.
- **Contre-exemple éventuel** : Lire un fichier dont l'existence est garantie par l'énoncé.
- **Remarque du binôme** : Hors noyau : aucun exercice de C18 dans la banque.
- **Exercices de la cible qui déclarent la source** : 0/0 
- **Décision de l'encadrant** : — · **Motif** : — · **Date** : —

## Prérequis déclarés par les exercices sans arc direct dans le graphe

Constat, sans décision : chaque exercice déclare des `prerequis_mobilises` ; ceux-ci ne correspondent pas toujours à un arc du graphe. Un arc éventuel à ajouter relève de l'encadrant.

| Exercice | Prérequis déclaré | Compétence de l'exercice | Dans le graphe |
|---|---|---|---|
| EX-C16-01 | C02 | C16 | chemin indirect |
| EX-C13-03 | C09 | C13 | aucun chemin |
| EX-C16-03 | C09 | C16 | aucun chemin |
| EX-C19-03 | C08 | C19 | aucun chemin |
| EX-C20-02 | C09 | C20 | chemin indirect |
| EX-C20-03 | C09 | C20 | chemin indirect |

## Contrôles automatiques à la génération (graphe livré, décisions non appliquées)

- Mode livré : aucune anomalie (acyclique, noyau accessible, chemins réalisables avec la banque du démonstrateur)
- Mode strict : aucune anomalie (acyclique, noyau accessible, chemins réalisables avec la banque du démonstrateur)
