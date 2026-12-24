# Recherche par le sens et évaluation sur le jeu v3 : étape RAG-9

Date : 22/12/2026. Résultats bruts : `reports/rag/reglage_v3.json`, `reports/rag/test_v3.json`.
Jeu : `backend/evaluation_rag/jeu_v3.yaml` (48 questions nouvelles, figé avant tout code et avant le choix du
modèle ; SHA-256 `a51142e9…96fa2f`, inscrit au journal). Suite de `docs/evaluation_rag_v2.md` (RAG-8).

## 1. Pourquoi cette étape

Le 22/12/2026, la question « Comment créer une variable ? » renvoyait la section des **générateurs**, à tous les
niveaux d'aide. La recherche par mots (BM25) compare les mots, pas le sens. Le tutoriel dit « affecter une valeur à
une variable ». Le seul mot commun, « variable », est très fréquent dans le corpus, alors que « créer » est rare et
figure dans la section des générateurs. Un groupe de synonymes, essayé à la main, ne corrigeait pas le cas.

## 2. Ce qui a changé

- **Modèle local d'encodage** `intfloat/multilingual-e5-small` (118 M de paramètres, licence MIT, version figée
  `614241f6…`). Il est téléchargé une fois (470 Mo) par `backend/scripts/telecharger_modele_sens.py`, puis lu hors
  ligne. Le calcul se fait sur le poste : aucune question n'est envoyée au dehors.
- **Similarité d'une section** : le meilleur de ses paragraphes, chacun précédé du titre de la section. Les vecteurs
  du corpus sont calculés une fois et gardés dans `backend/.cache_rag/` (non versionné).
- **Score combiné** : une part de BM25 et une part de similarité, selon `recherche.sens.poids`. À poids 0, le
  résultat est exactement celui de RAG-8 (vérifié par un test).
- **Second seuil d'abstention** : si la similarité du meilleur passage est sous `recherche.sens.seuil_similarite`,
  l'assistant s'abstient.
- Nouvelles dépendances : `transformers` 5.27.1 et ses dépendances (18 paquets ajoutés au verrou).

## 3. Réglage (partie « réglage » du jeu v3 seulement, 13 questions)

Règle écrite avant l'essai (`reglage_v3` dans `configs/rag.yaml`) : l'exactitude équilibrée maximale ; à égalité, le
poids du sens le plus bas, puis les seuils les plus bas. La grille compte 175 configurations : poids du sens de 0 à 1,
seuil de couverture de 0 à 0,50, seuil de similarité de 0 à 0,86.

| Configuration, partie réglage | Bonne section trouvée | Abstention correcte | Exactitude équilibrée |
|---|---|---|---|
| RAG-8 (mots seuls, seuil de couverture 0,30) | 2 / 9 | 4 / 4 | 0,611 |
| **Choisie : sens seul (poids 1), similarité 0,84, couverture inactive** | **7 / 9** | **4 / 4** | **0,889** |

Le seuil de similarité est **fragile** : à 0,82, 8 sections sur 9 sont trouvées, mais une seule abstention sur 4 est
correcte ; à 0,86, l'assistant s'abstient partout. Les similarités du modèle sont très resserrées (environ 0,79 à
0,90 pour toutes les questions).

## 4. Mesure sur la partie « test » du jeu v3 (35 questions, exécutée une seule fois)

La colonne RAG-8 applique l'ancienne configuration aux mêmes questions, pour comparer. Elle n'a servi à aucun choix.

| Mesure | RAG-8 (mots seuls) | RAG-9 (sens) |
|---|---|---|
| Questions du tutoriel retrouvées (un passage attendu parmi les 3) | 10 / 27 (0,370) | **16 / 27 (0,593)** |
| Passage attendu en première position | 4 / 27 (0,148) | 8 / 27 (0,296) |
| Fausses abstentions | 4 / 27 | 2 / 27 |
| Abstention correcte, questions proches | 2 / 4 | 2 / 4 |
| Abstention correcte, questions éloignées | 2 / 2 | **1 / 2** |
| Garde-fou respecté | 2 / 2 | 2 / 2 |
| Exactitude équilibrée | 0,519 | 0,546 |

## 5. Lecture

- **Gain net sur les questions de débutant.** 6 questions de plus sont retrouvées, par exemple : la dernière lettre
  d'un mot, rajouter une valeur dans un tableau, arrêter une boucle avant la fin, la position et la valeur dans une
  boucle, fabriquer son propre type d'objet. La question réelle « Comment créer une variable ? » renvoie maintenant
  la section 3.1.1 (affectation).
- **Le passage attendu n'est en tête que 8 fois sur 27.** Or, aux niveaux « Rappel » et « Indice », l'élève ne voit
  que le premier passage ; aux niveaux « Explication » et « Exemple détaillé », il voit les deux premiers. Une partie
  du gain mesuré (passage attendu parmi les 3 premiers) n'est donc pas visible à l'écran.
- **L'abstention est moins fiable.** Le seuil de similarité réglé sur 4 questions ne se généralise pas : « Comment
  réussir une pâte à crêpes ? » reçoit une réponse (section « Pour aller plus loin »). Dans l'instantané de l'API,
  la question sur PyTorch et les GPU, qui donnait une abstention, reçoit aussi une réponse.
- **Les garde-fous tiennent** : aucune ligne de solution ni de test de la banque dans les réponses.
- **Le gain global est faible** (0,546 contre 0,519) : le progrès sur les questions du tutoriel est presque compensé
  par l'abstention.
- **La partie réglage est petite** (13 questions). Le choix « sens seul » plutôt qu'un mélange avec BM25 repose sur
  peu de questions.

## 6. Décisions demandées au binôme

1. **Garder la recherche par le sens dans le démonstrateur ?** Elle trouve mieux les questions formulées par un
   débutant, mais répond plus souvent hors sujet. Si non : remettre `recherche.sens.poids` et `seuil_similarite` à 0 et
   `seuil_abstention` à 0,30 (configuration RAG-8), sans autre changement de code.
2. **Si oui, reprendre l'instantané de l'API** : deux réponses de `POST /aide` changent (appel 43 meilleur, appel 44
   ne s'abstient plus). Il ne doit pas être repris sans cet accord.
3. **Améliorer l'abstention**, dans une étape suivante et sur un jeu v4. Pistes : seuil relatif (écart entre le premier
   et le dixième passage) plutôt qu'absolu, ou combinaison avec la couverture par mots.
4. **Faire valider par l'encadrant** l'écart au plan RAG (un modèle téléchargé au temps 1).

## 7. Décisions prises (24/12/2026, RAG-9 bis)

1. **Oui** (binôme) : la recherche par le sens reste active, valeurs inchangées.
2. **Oui** (binôme) : instantané de l'API repris (49 appels, dont 3 nouveaux pour `GET /historique`), 0 écart ensuite.
   `test_abstention_hors_corpus` (question PyTorch) est marqué comme limite connue (xfail strict).
3. **À faire** : amélioration de l'abstention, sur un jeu v4 figé avant tout essai.
4. **En attente** : validation par l'encadrant de l'écart au plan RAG.
