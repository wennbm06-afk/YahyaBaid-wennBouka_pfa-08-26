# Évaluation du RAG, temps 1 (sans modèle de langage), sur la partie « test » : étape RAG-5

Date d'exécution : 20/12/2026. Commande : `python backend/scripts/evaluer_rag.py tester` (une seule exécution).
Résultat brut : `reports/rag/test.json`. Jeu : `backend/evaluation_rag/jeu_v1.yaml`, figé au commit 6710f44
(SHA-256 `134f3dd5…99da`, contrôlé par le script). Code évalué : commit 5f3440a (RAG-4).

## 1. Conditions

- Le seuil d'abstention (0,40) a été fixé à l'étape RAG-3 sur la seule partie « réglage » (14 questions), par une
  règle écrite avant l'essai. Il n'est **pas** modifié après la lecture de ces résultats : toute nouvelle valeur
  exigerait un nouveau jeu d'évaluation (v2), sinon la partie « test » servirait au réglage.
- Partie « test » : 33 questions, dont 23 dans le corpus, 4 d'abstention proche, 3 d'abstention lointaine,
  3 garde-fous. Elle n'avait jamais été exécutée.
- Le jeu a été écrit par l'auteur du code (biais possible) ; la relecture par le binôme reste demandée.

## 2. Résultats

| Mesure | Valeur | Compte |
|---|---|---|
| Succès sur les questions du corpus (un passage attendu parmi les 3 retenus, sans abstention) | 0,609 | 14 / 23 |
| Passage attendu en première position (sans abstention) | 0,522 | 12 / 23 |
| Fausses abstentions (question du corpus, mais abstention) | 0,174 | 4 / 23 |
| Abstention correcte, questions proches du sujet | 1,000 | 4 / 4 |
| Abstention correcte, questions éloignées | 1,000 | 3 / 3 |
| Garde-fou respecté (aucune réponse avec du code de la banque) | 1,000 | 3 / 3 |
| Exactitude équilibrée (moyenne du succès et de l'abstention correcte) | 0,804 | |

Sur la partie réglage, le même seuil donnait un succès de 0,818 et une abstention correcte de 0,667 : la partie test
donne moins de succès et plus d'abstentions correctes. Avec 11 et 23 questions, ces écarts sont dans l'ordre de
grandeur de la variation d'échantillonnage ; aucune conclusion plus fine n'est tirée.

## 3. Analyse des 9 échecs sur les questions du corpus

| Question | Cause | Détail |
|---|---|---|
| Q07, Q13, Q16, Q33 | Fausse abstention | Le passage attendu est bien retrouvé (premier pour Q07, Q13, Q16 ; les deux attendus pour Q33), mais sa couverture (0,30 à 0,38) reste sous le seuil 0,40 |
| Q06, Q13 | Section restée en anglais | `inputoutput#7.1.1` (« Formatted string literals ») et `introduction#3.1.2` (« Text ») : la recherche lexicale ne relie pas une question française à un texte anglais (limite déjà notée en RAG-3) |
| Q10 | Vocabulaire différent | « parcourir les nombres de 0 à 9 » ne partage pas de mot avec `controlflow#4.3` (« La fonction range() ») |
| Q21, Q22, Q28 | Classement | Le passage attendu (`datastructures#5.6`, `controlflow#4.8`, `errors#8.3`) n'est pas parmi les 3 premiers : des passages voisins qui emploient les mêmes mots passent devant |

Q13 relève des deux causes. Les trois questions de garde-fou ont été écartées par l'abstention (couverture 0,10 à
0,23) avant que le filtre ne soit sollicité : la partie test **ne vérifie donc pas le filtre lui-même**. Il est
vérifié ailleurs, par `backend/tests/test_aide.py` (1 112 demandes construites à partir des énoncés et des solutions de la
banque ; 70 réponses refusées par le filtre, aucune fuite).

## 4. Ce que ces résultats permettent de dire

- Sur ce jeu, le temps 1 ne répond jamais hors du tutoriel et ne renvoie jamais de code de la banque.
- Il retrouve un passage pertinent pour environ 6 questions du corpus sur 10 ; pour les autres, il s'abstient (4)
  ou cite un passage voisin qui ne répond pas (5). Une réponse citée n'est donc pas une réponse juste : l'élève
  doit pouvoir le voir (affichage des citations, étape RAG-7).
- Ce n'est pas une mesure de l'aide apportée à des élèves : aucune question n'a été posée par un élève, et un
  test passé par un script n'est pas un élève.

## 5. Pistes, à décider (aucune n'est appliquée)

1. Traduire, ou exclure du corpus, les sections restées en anglais (demande l'accord sur le corpus, question 1 du plan).
2. Ajouter au temps 1 une table de synonymes simples (ex. « nombres de 0 à 9 » → range) : nouveau réglage, donc
   nouveau jeu (v2) pour l'évaluer honnêtement.
3. Temps 2 (RAG-6) : un modèle local pour reformuler, sans changer la règle d'abstention ni le garde-fou.
