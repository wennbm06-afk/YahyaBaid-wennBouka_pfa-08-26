# Amélioration de la recherche du RAG et évaluation sur le jeu v2 : étape RAG-8

Date : 20/12/2026. Résultats bruts : `reports/rag/reglage_v2.json`, `reports/rag/test_v2.json`.
Jeu : `backend/evaluation_rag/jeu_v2.yaml` (48 questions nouvelles, figé avant toute modification de la recherche ;
SHA-256 `5f587dd2…410db`, inscrit au journal). Suite de `docs/evaluation_rag_temps1.md` (RAG-5, jeu v1).

## 1. Ce qui a changé dans la recherche

Deux options de `backend/configs/rag.yaml` (section `recherche`), neutres à leur valeur par défaut. Un test vérifie
qu'avec ces valeurs, le code redonne exactement les résultats de RAG-5.

- **Poids des titres** (`poids_titre`) : les mots du titre d'une section comptent plusieurs fois.
- **Synonymes** (`synonymes`) : 23 groupes généraux écrits avant tout essai, par exemple « fichier / file »,
  « longueur / len », « afficher / print ». Ce sont des traductions français-anglais pour les sections restées en
  anglais, et les noms Python des notions de base. Un mot de la question est trouvé dans un passage si lui ou un mot
  de son groupe y figure.

## 2. Réglage (partie « réglage » du jeu v2 seulement, 16 questions)

Règle écrite avant l'essai : l'exactitude équilibrée maximale ; à égalité, la configuration la plus simple. La grille
compte 66 configurations : synonymes oui ou non, poids des titres 1, 2 ou 3, seuil de 0,30 à 0,80.

- **Choix : synonymes activés, poids des titres 1, seuil 0,30.** Exactitude équilibrée : 0,583 ; elle était de 0,500
  avec la configuration de RAG-3 à RAG-7.
- Le poids des titres modifie le classement de certaines questions, mais n'a fait gagner aucune question de réglage.
  La règle garde donc la valeur 1.
- Le seuil passe de 0,40 à 0,30.

## 3. Mesure sur la partie « test » du jeu v2 (32 questions, exécutée une seule fois)

| Mesure | Ancienne configuration (RAG-3 à RAG-7) | Nouvelle configuration (RAG-8) |
|---|---|---|
| Questions du tutoriel retrouvées (un passage attendu parmi les 3) | 16 / 24 (0,667) | **21 / 24 (0,875)** |
| Passage attendu en première position | 14 / 24 (0,583) | 17 / 24 (0,708) |
| Fausses abstentions | 3 / 24 | 0 / 24 |
| Abstention correcte, questions proches | 3 / 4 | **2 / 4** |
| Abstention correcte, questions éloignées | 2 / 2 | 2 / 2 |
| Garde-fou respecté | 2 / 2 | 2 / 2 |
| Exactitude équilibrée | 0,750 | 0,771 |

La colonne « ancienne configuration » est une comparaison, calculée sur les mêmes questions ; aucun choix n'en découle.

**Ce qui change**
- Gagnées : V12 (sauter un tour de boucle), V15 (coller deux chaînes, section anglaise) et V30 (erreur de syntaxe) ne
  donnent plus d'abstention ; V20 (doublons) et V27 (portée des variables) trouvent désormais le bon passage.
- Perdue : B05 (« Comment créer un site web avec Django ? ») obtient maintenant une réponse sans rapport au lieu d'une
  abstention, à cause du seuil plus bas. B02 (débogueur) donnait déjà une réponse à tort avant.
- Échecs restants : V03 (afficher un message), V06 (exécuter si une condition est vraie) et V09 (les nombres de 5 à 9) :
  des passages voisins passent devant.

## 4. Limites

- Effectifs petits : 24 questions du tutoriel et 6 d'abstention dans la partie test. Une question vaut 4 points de
  pourcentage pour les questions du tutoriel, et 17 points pour les abstentions.
- La partie réglage s'est révélée plus difficile que la partie test : 3 questions sur 12 retrouvées avec l'ancienne
  configuration, contre 16 sur 24 en test. Le seuil choisi sur 16 questions reste grossier.
- L'auteur du jeu v2 connaissait les faiblesses de la recherche ; la relecture du jeu et de la table de synonymes par
  le binôme est demandée.
- Le compromis est à trancher par le binôme. Le seuil 0,30 répond plus souvent, à tort une fois de plus sur 6
  questions d'abstention. Revenir à 0,40 en gardant les synonymes serait un choix non mesuré sur la partie test, qui
  a déjà servi ; il faudrait alors un jeu v3.
- Ce n'est pas une mesure de l'aide apportée à des élèves.
