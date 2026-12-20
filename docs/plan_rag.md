# Plan du RAG : aide à l'apprenant (`POST /aide`, module `tutoring/`)

> **Statut : PLAN (étape RAG-0), rédigé le 20/12/2026. Aucun code écrit.** Le binôme a décidé de commencer le RAG
> alors que E1 (rejeu de niveau 2, PV signé) et E2 (décisions R8) ne sont pas clos. L'expertise S7 en faisait une
> condition préalable. Cette décision du binôme est inscrite au journal le même jour. Chaque étape ci-dessous
> s'arrête pour validation.

## 1. Cadre fixé par l'encadrant (journal du 16/12/2026)

- **Expertise S6, Q6.** RAG en S9–S10. Corpus approuvé et versionné. Jeu d'évaluation distinct. Le RAG n'exécute
  aucun code et ne modifie jamais la maîtrise.
- **Expertise S7, Q4.** Modèle local de préférence. Un service externe n'est possible qu'après approbation de l'école,
  sans donnée d'élève, sans code soumis et sans secret. Le corpus se limite aux supports autorisés.
- **Architecture (S2).** Le chemin « explication RAG » reste séparé du chemin « suivi + recommandation », pour que
  chacun soit évalué indépendamment.
- **Contrats figés (`api/contrats.py`).**
  - `DemandeAide` porte `apprenant_id`, `question`, `niveau_aide` et `exercice_id` (facultatif). `niveau_aide` vaut
    `rappel`, `indice`, `explication` ou `correction`.
  - `ReponseAide` porte `reponse`, `citations` (`document`, `version`, `passage_id`) et `abstention`.
- **Règle du démonstrateur.** L'API ne renvoie jamais les tests ni la solution d'un exercice.

## 2. Ce que le RAG fera, et ne fera pas

| Fera | Ne fera pas |
|---|---|
| Répondre à une question sur une notion, à partir des seuls passages du corpus approuvé | Exécuter du code, corriger une soumission, toucher à `etat_maitrise` ou à la recommandation |
| Citer chaque passage utilisé (document, version, passage) | Répondre sans citation : sans passage pertinent, il s'abstient (`abstention: true`) |
| Adapter la réponse au niveau demandé, du rappel à l'explication | Donner la solution ou les tests d'un exercice de la banque, même au niveau `correction` (voir question 4) |
| Journaliser la demande et la réponse pour l'évaluation | Envoyer la question, le code ou l'identifiant de l'apprenant à un service externe |

## 3. Conception en deux temps

**Temps 1 : recherche et réponse extractive, sans modèle de langage.**
- Le corpus est découpé en passages identifiés de façon stable, par exemple `document#section-n`.
- La recherche est lexicale (BM25), écrite en Python standard : aucun téléchargement, aucun service, un résultat
  déterministe donc rejouable et testable.
- La réponse est composée des passages retrouvés eux-mêmes, avec leurs citations.
- Le RAG s'abstient quand le meilleur score est sous un seuil. Ce seuil est fixé sur une partie « réglage » du jeu
  d'évaluation, jamais sur la partie « test ».

Ce temps 1 suffit à mesurer la recherche (le bon passage est-il retrouvé ?) et l'abstention (le RAG se tait-il hors
corpus ?), indépendamment de toute génération.

**Temps 2 : génération par un modèle local, seulement après validation du temps 1.**
- Le modèle reformule à partir des passages retrouvés, et seulement d'eux. Les citations viennent de la recherche,
  pas du modèle.
- Un contrôle vérifie que chaque citation renvoie à un passage réellement fourni ; sinon, le RAG s'abstient.
- Le modèle et sa version sont choisis et figés dans la configuration (question 2).
- Le poste de développement est saturé (2 cœurs, disque C: plein le 20/12/2026). Il faudra mesurer la faisabilité
  avant tout choix de modèle.

## 4. Fichiers prévus (une responsabilité par fichier, rien de codé en dur)

| Fichier | Rôle |
|---|---|
| `backend/corpus/` | Documents du corpus approuvé, avec un `manifeste.yaml` (source, licence, version, empreinte SHA-256, approbation) |
| `backend/configs/rag.yaml` | Paramètres : découpage, nombre de passages, seuil d'abstention, gabarits par niveau d'aide, modèle (temps 2) |
| `src/pfa08/tutoring/corpus.py` | Lecture du manifeste, contrôle des empreintes, découpage en passages |
| `src/pfa08/tutoring/recherche.py` | Index BM25 et recherche |
| `src/pfa08/tutoring/reponse.py` | Composition de la réponse, des citations et de l'abstention, selon le niveau d'aide |
| `src/pfa08/tutoring/garde_fous.py` | Refus de toute réponse qui contient une solution ou un test de la banque (comparaison avec la banque) |
| `src/pfa08/api/routes/aide.py` | Route `POST /aide` : valide, appelle `tutoring/`, renvoie, sans logique métier |
| `backend/evaluation_rag/` | Jeu d'évaluation distinct : questions, passages attendus, questions hors corpus, parties « réglage » et « test » |
| `tests/test_rag_*.py` | Tests unitaires et d'API, dont un test prouvant que l'aide ne change ni l'état BKT ni la recommandation |

## 5. Étapes (une à la fois, arrêt et validation après chacune)

| Étape | Contenu | Bloquée par |
|---|---|---|
| RAG-0 | Ce plan ; décision du binôme au journal | — |
| RAG-1 | Corpus : choix des supports, manifeste, licences, empreintes ; approbation | questions 1 et 3 |
| RAG-2 | Jeu d'évaluation distinct (réglage et test), écrit **avant** tout réglage | RAG-1 |
| RAG-3 | Temps 1 : `corpus.py`, `recherche.py`, `reponse.py`, `garde_fous.py`, tests | RAG-1 |
| RAG-4 | Route `POST /aide`, tests d'API (contrat figé, aucune fuite de la banque, BKT inchangé), instantané de l'API | RAG-3 |
| RAG-5 | Évaluation du temps 1 sur la partie « test » : rappel des passages, taux d'abstention correcte, rapport | RAG-2, RAG-4 |
| RAG-6 | Temps 2 (modèle local) : faisabilité mesurée, puis intégration | question 2 |
| RAG-7 | Interface : bouton d'aide et affichage des citations | décision du binôme, nouvelle fonction d'interface |

## 6. Questions à trancher

1. **Corpus.** Quels supports sont autorisés ? Par exemple, le cours de l'EMSI (droits ?), ou le tutoriel officiel de
   Python (licence PSF, redistribution permise). Qui approuve le corpus : l'encadrant ?
2. **Modèle (temps 2).** Lequel, et sur quelle machine ? Un service externe demande l'approbation de l'école (Q4).
3. **Langue.** Corpus et réponses en français seulement ? Le tutoriel officiel de Python existe en traduction
   française.
4. **Niveau `correction`.** Que doit-il contenir, puisque la solution ne doit jamais être donnée ? Je propose : une
   explication de la notion avec un exemple pris dans le corpus, jamais le code d'un exercice de la banque.
5. **Pseudonyme.** `apprenant_id` est dans le contrat. Le journal des demandes d'aide doit-il le garder ? Je propose
   de le garder sous la même règle que les traces (protocole R11, § 6).
