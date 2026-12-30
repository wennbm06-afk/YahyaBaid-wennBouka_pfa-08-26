# Rapport d'avancement n° 7 — PFA 08 : tuteur pédagogique intelligent

| | |
|---|---|
| Établissement | EMSI Casablanca |
| Projet | PFA 08 — Tuteur pédagogique intelligent (Python, noyau de 15 compétences) |
| Binôme | BAID Yahya, BOUKA WENN |
| Encadrant | Pr. Mohammed MESTARI |
| Jalon | S7 — du prototype à l'application : démonstrateur utilisable de bout en bout |
| Date | 15 décembre 2026 |
| Repères (commits) | séparation backend / frontend `72648b2`, `6bdb2a8` ; découpage de l'API `fd2d01c` ; routes de l'interface `7413d98` ; interface `4b8a3d1` ; test de bout en bout `a206b34` ; aperçu `72f1075` ; refonte `15fe9c9` ; banque v1 `897a33c` ; objectif `14ab1ad` ; grille v1 `18e69fa` |

## 1. Problématique

À la fin de S6, le tuteur n'existait que sous forme d'API et de scripts d'évaluation. Il savait suivre un
apprenant et recommander un exercice, mais personne ne pouvait s'en servir comme d'une application.

**Question de S7.** Peut-on rendre le tuteur utilisable par un élève, dans un navigateur, sans réécrire la logique
de S1 à S6, sans changer la configuration K_ref, et sans modifier une seule sortie de `reports/s5/` ni de
`reports/s6/` ?

**Écart déclaré avec le plan du rapport n° 6 (§10).** Ce plan prévoyait pour S7 la transcription des grilles de
relecture, l'exécution des 7 tests PostgreSQL et le scellement d'un protocole S7 (correctif (c) ou écart de
définition). **Aucun de ces trois travaux n'a été fait.** Le binôme a choisi, le 11/12, de construire d'abord
l'application. Ces points sont repris au §6 et au §10.

## 2. Questions traitées

| | Question | Réponse courte | Section |
|---|---|---|---|
| Q1 | Le code peut-il être réorganisé sans changer les résultats ? | Oui : backend et frontend séparés, sorties de S5 et S6 identiques (SHA-256) | 5.1, 5.2 |
| Q2 | Un élève peut-il suivre tout le parcours dans un navigateur ? | Oui : 19 contrôles sur 19 dans un vrai navigateur, aucune erreur dans la console | 5.4, 5.5 |
| Q3 | L'interface peut-elle exposer les tests ou les solutions ? | Non : liste blanche côté API, vérifiée par des tests et dans le HTML de la page | 5.3 |
| Q4 | Pourquoi le premier exercice d'un apprenant neuf était-il EX-C05-01 ? | Faute d'exercices : 9 compétences du noyau sur 15 n'en avaient aucun ; le choix venait d'un départage par identifiant | 5.6 |
| Q5 | La banque permet-elle à P2 de couvrir tout le noyau ? | Oui depuis le 13/12 : 45 exercices, un par compétence et par difficulté ; tous à valider | 5.6 |
| Q6 | Peut-on laisser l'élève choisir ce qu'il travaille sans abandonner la recommandation ? | Oui : objectif choisi par l'élève, prérequis **proposés** par le tuteur, jamais imposés | 5.7 |

## 3. Compte rendu et niveaux de preuve

| Résultat | Chiffre recalculable | Artefact | Hypothèse restant à valider |
|---|---|---|---|
| Réorganisation sans effet sur S5 et S6 | Empreintes SHA-256 de `reports/s5/` et `reports/s6/` identiques avant et après (11/12 et 13/12) | `git status`, `backend/scripts/empreintes.py` | — |
| Découpage de l'API à comportement identique | Même réponse pour 38 appels et même schéma OpenAPI, avant et après | commit `fd2d01c` | — |
| Tests du backend | 218 réussis, 7 ignorés (PostgreSQL), 225 au total, exécution du 13/12 (133 au rapport n° 6) | `cd backend && python -m pytest -q` | Les 7 tests PostgreSQL n'ont toujours pas tourné |
| Parcours de bout en bout | 19 contrôles sur 19 (11 le 11/12, 12 le 12/12, 19 le 13/12) | `docs/test_parcours_apprenant.md`, `docs/captures/` | Essai à la main par des élèves : non fait |
| Banque complète sur le noyau | 45 exercices (6 + 39), 15 × 3 difficultés ; 39 solutions sur 39 passent leurs tests dans le bac à sable | `backend/domain_model/exercises/`, `docs/grille_relecture_exercices_v1.csv` | Validation pédagogique par l'encadrant (R8) |
| Mode objectif | 28 tests dédiés ; 6 contrôles dans le navigateur | `backend/tests/test_objectif.py` | Intérêt pédagogique : non mesuré |

## 4. Règles suivies pendant la construction

- **La logique de S1 à S6 n'est pas réécrite.** En particulier, `recommendation/politiques.py` n'a pas été
  modifié : les nouveaux modules appellent ses méthodes publiques.
- **Le démonstrateur reste sur K_ref** (a priori de S5). En changer reste votre décision (question 2 du rapport n° 6).
- **Les chiffres restent recalculables.** Les sorties de `reports/s5/` et `reports/s6/` ont été contrôlées par
  empreinte SHA-256 à chaque étape qui touchait le backend.
- **Le frontend ne parle au backend que par l'API HTTP.** Il n'importe aucun fichier du backend, et les routes
  ne contiennent aucune logique métier.
- **Aucune valeur codée en dur.** Les réglages sont dans `backend/configs/demonstrateur.yaml` et `frontend/src/config.ts`.
- **L'API ne renvoie jamais les tests ni les solutions des exercices.**
- **Chaque décision est datée et justifiée** dans `docs/journal_decisions.md` (31 entrées du 11 au 13/12).

## 5. Travaux et résultats

### 5.1 Séparation du backend et du frontend (11/12)

- Tout le Python passe sous `backend/` par `git mv` seul (commit `72648b2`, aucun contenu modifié).
- Les chemins sont ensuite recalculés à partir de deux racines, définies une seule fois dans
  `pfa08/chemins.py` : `backend/` pour le code et les configurations, la racine du dépôt pour `reports/`,
  `data/` et `docs/` (commit `6bdb2a8`).
- Les rapports n° 1 à 6 et les protocoles scellés citent les anciens chemins. Ils ne sont pas modifiés ; une
  table de correspondance est en fin de journal.

### 5.2 Découpage de l'API (11/12)

- Les routes passent dans `api/routes/`, un fichier par groupe.
- La logique qu'elles contenaient (correction, mise à jour BKT, recommandation, enregistrement) passe dans un
  module métier, `pfa08/tuteur/service.py`, qui n'importe ni l'API ni FastAPI.
- **Contrôle :** un instantané de 38 appels et du schéma OpenAPI, pris avant le découpage, est retrouvé à
  l'identique après.

### 5.3 Routes ajoutées pour l'interface

| Route | Rôle | Date |
|---|---|---|
| `GET /competences` | Référentiel, noyau, prérequis, seuil de maîtrise et L0 | 11/12 |
| `GET /exercices?competence=…`, `GET /exercices/{id}` | Énoncé et difficulté, **jamais** les tests ni la solution (liste blanche) | 11/12 |
| `GET /recommandations/{id}/apercu` | Même calcul que `GET /recommandations/{id}`, **sans enregistrement** | 12/12 |
| `?objectif=Cxx` sur les deux routes de recommandation | Recommandation vers une compétence choisie par l'élève (§5.7) | 13/12 |

**Pourquoi l'aperçu.** `GET /recommandations/{id}` enregistre chaque recommandation émise (comportement S5).
L'écran de progression, qui l'appelait pour afficher la justification, ajoutait donc une recommandation à
l'historique à chaque consultation. L'aperçu corrige cela sans toucher à la logique de S5.

**Réglages déplacés en configuration :** origines CORS (uniquement l'interface), limites du bac à sable (5 s,
3 s de CPU, 256 Mo : valeurs de S2, comportement inchangé).

### 5.4 Interface apprenant (11–13/12)

**Technique :** React, Vite et TypeScript (mode strict). L'éditeur de code (Monaco) et les polices sont servis
par l'application elle-même : l'interface fonctionne sans Internet et n'envoie le code de l'élève à aucun service tiers.

**Trois écrans :**
- **Accueil :** un pseudonyme seul (3 à 32 caractères, sans espace), gardé dans le navigateur. Aucun nom, aucun
  courriel, aucun mot de passe (protocole R11).
- **Exercice :** énoncé, note du tuteur (« Pourquoi cet exercice ? », avec la formule de P2 posée en facteurs :
  besoin × préparation × diversité), éditeur, correction dans le bac à sable du serveur, puis maîtrise avant → après.
- **Progression :** carte des 15 compétences du noyau reliées par leurs prérequis (anneau rempli selon la
  maîtrise), chiffres clés, prochain défi et détail par compétence.

**Défauts trouvés et corrigés :**
- **Double arrondi.** La même maîtrise s'affichait à 62 % dans une barre et à 63 % dans la justification
  (0,62496 arrondi à 0,6250 par `politiques.py`). L'interface affiche désormais la valeur exacte lue dans
  `GET /etat` ; la logique de S5 n'est pas modifiée.
- **Sécurité des dépendances.** Monaco 0.58 imposait une version de `dompurify` visée par deux avis de sécurité.
  La version corrigée est imposée ; `npm audit` signale 0 vulnérabilité.

**Constat, sans modification :** sur une machine très chargée, le bac à sable peut dépasser sa limite de 5 s.
Une réponse juste est alors comptée « temps dépassé ». Relever la limite est un réglage du poste
(`bac_a_sable.delai_s`), pas une décision de méthode.

### 5.5 Test de bout en bout dans un navigateur

Le parcours est piloté dans Microsoft Edge par le protocole DevTools, avec de vrais clics et une vraie saisie
au clavier. Un pseudonyme neuf est utilisé à chaque passage. Résultats du 13/12, **observés** :

| Étape | Observé |
|---|---|
| Pseudonyme « Jean Dupont » | refusé, avec message |
| Premier exercice | `EX-C01-01`, justification P2, aucun test ni solution dans le HTML |
| Réponse fausse, puis juste | maîtrise de C01 : 17 %, puis 62 % (réussite prévue avant chaque réponse : 30 %, puis 28 %) |
| Exercice suivant | `EX-C02-01` ; C01 au même pourcentage dans le résultat, la justification et la barre de progression |
| Objectif C05 choisi sur la carte | exercice `EX-C05-01` ; prérequis proposés C02, C01, C03 (scores P2 : 0,50 ; 0,375 ; 0,16) |
| Détour, retour, « Laisser le tuteur choisir » | conformes ; objectif effacé du navigateur |

Aucune erreur dans la console. Une seule fois, au premier passage sur l'interface refaite, une exception
JavaScript non détaillée a été signalée ; elle ne s'est pas reproduite sur les passages suivants. Cause non
établie (hypothèse : rechargement à chaud de l'outil de développement).

**Non couvert :** le stockage PostgreSQL, les écrans « parcours terminé » et « objectif atteint » (ce dernier
est couvert par les tests du backend), un dépassement de temps provoqué, et Firefox.

### 5.6 Banque d'exercices v1 (13/12)

**Constat.** La banque de S2 comptait 6 exercices réels. 9 compétences du noyau sur 15 n'en avaient aucun.
Pour un apprenant neuf, P2 donne le meilleur score à C01 (0,80, aucun prérequis), mais C01 n'avait pas
d'exercice. Le premier exercice proposé, `EX-C05-01`, venait donc d'un départage par identifiant entre six
compétences à égalité (0,16), et non du score.

**Travail.**
- 39 exercices écrits (`banque_v1.yaml`), pour qu'il y ait exactement **un exercice par compétence du noyau et
  par difficulté (1, 2, 3)** : 45 avec les 6 de S2, qui ne sont pas modifiés.
- Chaque solution de référence passe ses tests dans le bac à sable, et un code vide les échoue (contrôle
  automatique pour les 45).
- La banque est désormais lue à un seul endroit (`tuteur/banque.py`), à partir de la liste de fichiers de la
  configuration. Les identifiants en double sont refusés.
- **Effet :** le premier exercice d'un apprenant neuf devient `EX-C01-01`, conforme au score de P2.
- Les expériences de S5 et S6 n'utilisent pas cette banque (elles utilisent la banque de contrôle synthétique) :
  leurs résultats ne changent pas.

**Statut : les 39 exercices sont `a_valider`.** Ils n'ont aucune valeur pédagogique établie tant que vous ne les
avez pas relus (R8, §5.8).

### 5.7 Objectif choisi par l'élève (13/12)

**Motif.** Le tuteur choisissait seul la compétence travaillée. Le binôme a voulu que l'élève puisse choisir ce
qu'il veut apprendre, et que le tuteur l'accompagne sans l'enfermer.

**Fonctionnement.**
- Sur la carte de progression, l'élève touche une compétence puis « Travailler cette compétence ».
- Le tuteur recommande un exercice **de cette compétence** : c'est la politique demandée (P2 par défaut),
  appliquée à la banque restreinte à l'objectif. Le score et la justification sont donc ceux de P2.
- Il **propose** jusqu'à 3 prérequis encore fragiles sur le chemin de l'objectif, classés par score P2, chacun
  avec l'exercice que P2 choisirait. L'élève peut faire un détour par l'un d'eux, ou aller droit à l'objectif.
- Le chemin suit les arcs « obligatoire » et « recommandé ». Les arcs « approfondissement » sont exclus, car
  « sans effet bloquant » d'après le référentiel. Ces deux réglages sont en configuration.
- « Laisser le tuteur choisir » rétablit le comportement d'origine.
- Une compétence hors du noyau est refusée (code 422), une compétence inconnue aussi (404).

**Observation.** Pour un débutant, les prérequis proposés sont presque toujours C01, C02 et C03 : P2 classe en
premier les bases du graphe. C'est cohérent avec la formule, mais c'est un choix à discuter (question 3).

### 5.8 Grille de relecture des 39 nouveaux exercices (13/12)

- Fichier séparé, `docs/grille_relecture_exercices_v1.csv`, avec les mêmes colonnes de décision que la grille de S2.
- La grille de S2 et celle des arcs restent identiques : elles figurent dans les empreintes du rejeu.
- La colonne « solution de référence » vient d'une exécution réelle dans le bac à sable : 39 sur 39 passent.
- 29 exercices portent un point d'attention, dont :
  - **8 consignes de méthode que les tests ne peuvent pas vérifier** (« avec une boucle while », « sans sum() »,
    « avec try / except »…) : une solution qui les ignore est quand même acceptée ;
  - **des choix de contenu :** « y » compté comme voyelle, accents non comptés (EX-C08-02) ; découpage des mots
    (EX-C11-02) ; « nan » accepté comme nombre (EX-C16-03) ;
  - **des difficultés discutables :** EX-C19-01 en difficulté 1, EX-C04-03 qui suppose un formatage absent du
    référentiel, EX-C13-03 dont l'énoncé décrit le piège ;
  - **un format nouveau** pour C20 : l'élève écrit une fonction de test qui reçoit la fonction à tester.

## 6. Suites données aux points ouverts du rapport n° 6

| Point | État | Commentaire |
|---|---|---|
| Transcrire vos décisions sur les grilles des arcs et des exercices (R8) | **Non fait** | Colonnes de décision toujours vides dans le dépôt |
| Reporter vos réponses aux 4 questions du rapport n° 6 au journal | **Non fait** | [à compléter par le binôme : réponses reçues ou non] |
| Exécuter les 7 tests PostgreSQL | **Non fait** | Toujours aucun serveur PostgreSQL sur ce poste |
| Rédiger et sceller le protocole S7 (correctif (c) et/ou écart de définition) | **Non fait** | Attend vos réponses aux questions 3 et 4 du rapport n° 6 |
| Préparer la collecte de traces (R11) | **Non fait** | L'interface est prête à servir de support ; aucune donnée collectée |
| PV de rejeu et protocole de collecte (rapport n° 6, §6) | [à compléter] | Références à reporter dans le dépôt |

## 7. Ce que S7 montre / ne montre pas

**S7 montre :**
- qu'un élève peut suivre tout le parcours du tuteur dans un navigateur (pseudonyme, exercice recommandé et
  justifié, correction isolée, maîtrise mise à jour, progression), sur 19 contrôles automatisés ;
- que cette application a été construite sans changer la logique de S5 et S6 ni leurs résultats ;
- que l'API ne laisse passer ni les tests ni les solutions ;
- que la banque couvre désormais tout le noyau, et que le premier choix de P2 n'est plus un artefact de la banque ;
- que l'élève peut choisir son objectif, le tuteur gardant un rôle de conseil sur les prérequis.

**S7 ne montre pas :**
- un effet pédagogique : aucun élève réel n'a utilisé l'interface ;
- la qualité des 39 nouveaux exercices : ils ne sont pas relus ;
- le fonctionnement avec PostgreSQL : non testé ici ;
- un progrès sur la surestimation de la maîtrise constatée en S6 : le démonstrateur reste sur K_ref, avec les
  mêmes limites.

## 8. Limites

- **Démonstrateur, pas produit.** Pas d'authentification (pseudonyme seul) ; bac à sable isolé par processus,
  suffisant pour un prototype, pas pour un usage réel (il faudrait un conteneur sans réseau).
- **Données en mémoire** sans PostgreSQL : elles disparaissent à l'arrêt de l'API.
- **Interface lourde :** l'éditeur Monaco inclus donne un paquet principal d'environ 4,4 Mo (1,1 Mo compressé).
  Acceptable en local, à réduire pour un déploiement.
- **Tests du navigateur pilotés par script :** ils vérifient le comportement, pas l'ergonomie. Un essai à la main
  reste prévu lors de la démonstration.
- **Mode objectif :** son ordre de proposition des prérequis découle de P2 et n'a pas été évalué auprès d'élèves.

## 9. Questions à l'encadrant

1. **Banque v1.** Pouvez-vous relire les 39 exercices avec `docs/grille_relecture_exercices_v1.csv`, en
   tranchant en priorité les 8 consignes non vérifiables (les garder, les retirer, ou les faire vérifier) ?
2. **Mode objectif.** Le principe « l'élève choisit, le tuteur propose sans imposer » vous convient-il ? Faut-il,
   au contraire, bloquer un objectif dont un prérequis obligatoire n'est pas maîtrisé ?
3. **Ordre des prérequis proposés.** Les classer par score P2 fait remonter les bases du graphe (C01 à C03) pour
   un débutant. Préférez-vous privilégier les prérequis **directs** de l'objectif ?
4. **Assistant RAG (S8).** Quel corpus de référence retenir (cours de l'école, documentation Python officielle,
   autre) ? Un modèle de langage local est-il exigé, ou un service externe est-il acceptable ?
5. **Questions du rapport n° 6.** Les questions 1 à 4 du rapport n° 6 restent ouvertes de notre côté :
   pouvez-vous nous confirmer vos réponses, pour que nous les reportions au journal ?

## 10. Prochaines étapes

| Semaine | Travaux | Critère de réception |
|---|---|---|
| S8 | Assistant d'aide (RAG) : route `POST /aide` (contrats `DemandeAide` et `ReponseAide` déjà figés), réponses avec citations et abstention, bouton d'aide dans l'écran d'exercice | Chaque réponse cite ses sources ou s'abstient ; jamais la solution de l'exercice ; tests automatiques ; sorties de S5 et S6 identiques |
| S8 | Transcrire vos décisions (grilles R8, banque v1) et vos réponses au journal | Colonnes de décision remplies et datées |
| S8 | Exécuter les 7 tests PostgreSQL | 225 tests réussis, 0 ignoré |
| S9 | Protocole S7 scellé (correctif (c) et/ou écart de définition), selon vos réponses | Commit de scellement antérieur à tout code de correctif ; nouvelles graines |
| S9 | Essai de l'interface avec quelques élèves, dans le cadre du protocole R11 | Consentements recueillis avant toute collecte |

**Lancer l'application** (détail dans le README, §5) :
- API : `uvicorn --app-dir backend/src pfa08.api.app:app` ;
- interface : `cd frontend`, `npm install`, puis `npm run dev`, et ouvrir http://localhost:5173.
