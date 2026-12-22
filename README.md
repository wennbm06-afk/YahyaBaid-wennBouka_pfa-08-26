# PFA 08 : Tuteur pédagogique intelligent

**EMSI Moulay Youssef · Projet de fin d'année 2026–2027**
BAID Yahya · BOUKA WENN / encadrant : Pr. Mohammed MESTARI

[![Ouvrir dans Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/wennbm06-afk/YahyaBaid-wennBouka_pfa-08-26/blob/main/notebooks/PFA08_tester_les_scripts.ipynb)

> **Tester tous les scripts en un clic.** Le notebook [`notebooks/PFA08_tester_les_scripts.ipynb`](notebooks/PFA08_tester_les_scripts.ipynb)
> installe le projet, télécharge le corpus, exécute les scripts de S2 à S5 et compare chaque résultat aux valeurs
> des rapports. Dans Colab : *Exécution → Tout exécuter*. Mode `rapide` ≈ 15 à 20 min (36 contrôles) ;
> mode `complet` réentraîne aussi DKT (plusieurs heures). Le procès-verbal de rejeu est produit à la fin.

Ce dépôt contient le code, les données de contrôle et toutes les preuves des rapports d'avancement du
PFA 08 : un tuteur qui **estime ce qu'un apprenant maîtrise**, **choisit l'exercice suivant** et, à terme,
**explique ses erreurs** à partir de supports de cours. La matière visée est l'initiation à la
programmation Python.

> **Ce qui est démontré, et ce qui ne l'est pas.** Les modèles de suivi sont évalués sur des traces publiques
> d'élèves en mathématiques (ASSISTments 2009-2010), faute de traces Python. Les résultats mesurent donc une
> qualité de **prédiction** ; ils ne prouvent aucun gain d'apprentissage en Python. Chaque rapport sépare
> ce qui est recalculable, ce qui demande un rejeu et ce qui reste une hypothèse.

---

## 1. Le projet en une figure

```mermaid
flowchart LR
    A[Réponse de l'apprenant] --> B[Correction isolée<br/>tests automatiques]
    B --> C[Suivi des connaissances<br/>BKT : maîtrise par compétence]
    C --> D[Recommandation<br/>P0 · P1 · P2]
    D --> E[Exercice suivant<br/>+ justification]
    C -.-> F[(PostgreSQL<br/>historique des états)]
    D -.-> F
    G[Assistant RAG<br/>S9-S10, à venir] -.-> A
```

Le tuteur repose sur trois briques, construites et évaluées séparément :

| Brique | Question à laquelle elle répond | Modèles | Comment on l'évalue |
| --- | --- | --- | --- |
| Suivi des connaissances | « Quelle est la probabilité que l'élève maîtrise cette compétence ? » | K0a, K0b (références), BKT, DKT | Prédire la réponse suivante d'élèves jamais vus (AUC, log-loss, calibration) |
| Recommandation | « Quel exercice lui donner maintenant ? » | P0 (hasard), P1, P2 | Scénarios écrits avant le code + apprenant simulé indépendant de BKT |
| Assistant RAG (S9–S10) | « Explique-moi mon erreur » | à cadrer | Fidélité aux sources, abstention hors corpus |

> **Noms des politiques.** Depuis S6, les politiques de recommandation s'appellent **P0, P1, P2** ; le
> protocole, les scénarios et les sorties de S5 (`reports/s5/`) les nomment R0, R1, R2 (P0 = R0, P1 = R1,
> P2 = R2). Le changement évite la confusion avec les recommandations R1 à R13 de l'encadrant. L'API et le
> code refusent les anciens noms ; voir `docs/journal_decisions.md`.

Le domaine est décrit par un référentiel de **20 compétences Python** (`C01` variables … `C20` tests),
dont un **noyau de 15** utilisé par le démonstrateur, reliées par **32 prérequis typés**
(obligatoire / recommandée / approfondissement). Seul un arc obligatoire **validé par l'encadrant** peut
bloquer un exercice ; aucun ne l'est encore.

## 2. Où en est le projet 

| Semaine | Jalon | Résultat principal | Preuves dans le dépôt |
| --- | --- | --- | --- |
| S2 | Données et architecture | ASSISTments audité : 525 534 → 312 232 interactions après nettoyage (92 373 lignes retirées par les deux filtres antérieurs, compétence manquante et `original` ≠ 1, puis 120 929 au dédoublonnage ; le brut compte 123 778 doublons au sens (commande, compétence)) ; partition 70/15/15 **par apprenant** (2 914 / 624 / 625) | `reports/audit/`, `data/splits/`, `reports/graph/` |
| S3 | Références K0 et BKT | AUC test : K0a 0,622 · K0b 0,713 · BKT 0,717 | `reports/resultats_s3.json`, `docs/note_bkt.md` |
| S4 | DKT | AUC test 0,755, soit +0,042 sur K0b [IC 95 % +0,037 ; +0,047] ; stable sur 5 graines (+0,0430 ± 0,0010) ; rejeu à l'identique dans un environnement neuf | `reports/resultats_s4.json`, `reports/dkt/`, `reports/rejeu/` |
| S5 | Recommandation | P2 respecte 10 scénarios sur 10, P1 8, P0 1 (R2, R1, R0 dans le rapport n° 5) ; **mais face à un apprenant simulé, aucune politique ne mène à la maîtrise** (BKT surestime la maîtrise) ; PostgreSQL branché | `reports/s5/`, `docs/protocole_s5.md` |
| S6 | Correctifs du suivi | Protocole scellé avant les correctifs ; évaluation unique : (a) preuve sur un exercice difficile **inefficace** (redondante avec les paliers de difficulté de P1 et P2, diagnostic post hoc) ; (b) a priori prudents (L0, T et G modifiés, plus large que la « transition plus faible » annoncée au rapport n° 5) **partiel** : fausses maîtrises −28 % (50 % visés), compétences maîtrisées +0,07 sur 15 ; l'apprenant simulé ne maîtrise toujours presque rien (0,82 sur 15 ; oracle 15) | `reports/s6/`, `docs/protocole_s6.md` |
| S7 | Démonstrateur | Python passé sous `backend/`, API découpée (routes / service métier), interface apprenant React + TypeScript, banque v1 (39 exercices, 3 par compétence du noyau, **à valider**), mode objectif ; expertise S7 : validation partielle, sous condition de clore E1 à E4 | `backend/`, `frontend/`, `docs/captures/` |
| S8 | Intégrité avant toute nouvelle fonction | E3 et E4 clos (tests PostgreSQL exécutés ; protocole S7 scellé) ; E1 et E2 encore ouverts (rejeu de niveau 2 et PV non signé ; décisions de l'encadrant attendues sur les dossiers R8). Corrections autorisées faites : limites affichées (B1), incidents de correction sans mise à jour BKT (B2), états versionnés, aperçu sans effet et `POST /recommandations` idempotent (B3), correctif (a) testé comme garde-fou configurable (B4) | `docs/suivi_s8.md`, `docs/journal_decisions.md`, `reports/rejeu/` |
| S9 → S12 | Campagne unique du protocole S7 (après clôture de E1 à E4), traces Python (R11), RAG (S9–S10), intégration | à venir | — |

Le résultat négatif de S5 est assumé : le protocole était scellé avant l'expérience, et les correctifs
sont reportés en S6, à évaluer sur des scénarios nouveaux. Le résultat de S6 l'est aussi : la surestimation
par BKT n'explique pas à elle seule l'échec en simulation. Le démonstrateur reste sur la configuration de S5,
aucun correctif n'ayant obtenu le verdict « efficace » fixé à l'avance. Depuis S8 (B4), le correctif (a) peut être
passé au tuteur comme garde-fou configurable, à la demande de l'encadrant ; le démonstrateur ne l'active pas.

## 3. Démarrer en 5 minutes (sans télécharger de données)

```bash
git clone https://github.com/wennbm06-afk/YahyaBaid-wennBouka_pfa-08-26
cd YahyaBaid-wennBouka_pfa-08-26
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r backend/requirements.txt
cd backend
python -m pytest -q                # 340 tests passent ; 21 tests PostgreSQL sont ignorés sans serveur
python scripts/run_recommandation.py   # P0, P1, P2 sur les 10 scénarios (étiquetés R0-R2, comme en S5)
```

Les tests se lancent depuis `backend/` (où se trouve `pytest.ini`). Les scripts calculent leurs chemins
eux-mêmes : on peut les lancer depuis `backend/` comme depuis la racine (`python backend/scripts/...`).

Python 3.11 ou plus récent. Les tests couvrent le graphe, le nettoyage, la partition, BKT (exemples
calculés à la main), DKT (causalité au niveau de la commande), la recommandation, l'exécution isolée
(cinq verdicts, incidents de correction), l'API (états versionnés, aperçu sans effet, émissions idempotentes,
aucune fuite de tests ni de solutions) et le correctif (a). Sur un poste très chargé, l'interpréteur peut ne pas
démarrer à temps : la soumission est alors un « incident technique », que les tests rejouent avec la même
requête, comme le ferait l'interface (`backend/tests/rejeu_incident.py`).

## 4. Reproduire tous les résultats

Le corpus brut (83 Mo) n'est pas versionné. Le télécharger dans `data/raw/` ; le script d'audit vérifie
son empreinte SHA-256 et s'arrête si ce n'est pas la bonne édition.

```bash
curl -L -o data/raw/assistments_2009_2010_skill_builder_original.csv \
  https://raw.githubusercontent.com/CAHLR/pyBKT-examples/master/data/as.csv

bash backend/scripts/rejeu.sh      # toute la chaîne S2 → S5 dans un environnement neuf (≈ 40 min, 2 cœurs CPU)
COMPLET=1 bash backend/scripts/rejeu.sh  # + réentraînements longs : 5 graines DKT, fenêtres 100 et 400 (≈ 25 min de plus)
```

Chaque étape écrit son journal dans `reports/rejeu/`, puis `backend/scripts/empreintes.py` calcule les empreintes
des artefacts. Le détail (valeurs attendues, tolérance) est dans `docs/rejeu.md`.

Les étapes peuvent aussi être lancées une à une, depuis la racine du dépôt :

| Étape | Commande | Sortie |
| --- | --- | --- |
| S2 · graphe de prérequis | `python backend/scripts/check_graph.py` | `reports/graph/` |
| S2 · audit et partition | `python backend/scripts/run_audit_and_split.py` | `reports/audit/`, `data/splits/` |
| S3 · K0a, K0b, BKT | `python backend/scripts/run_kt_experiments.py` puis `bootstrap_ci.py` | `reports/resultats_s3.json` |
| S4 · DKT | `python -u backend/scripts/run_dkt.py` (≈ 17 min) | `reports/dkt/` |
| S4 · comparaison et incertitude | `python backend/scripts/evaluate_s4.py` | `reports/resultats_s4.json`, `reports/s4/` |
| S4 · 5 graines | `python -u backend/scripts/run_dkt_graines.py` | `reports/dkt/graines.csv` |
| S5 · scénarios | `python backend/scripts/run_recommandation.py` | `reports/s5/scenarios.csv` |
| S5 · simulation | `python backend/scripts/run_simulation.py 150` (400 : exploratoire) | `reports/s5/simulation*.json` |
| S5 · ordre et fenêtres | `python backend/scripts/audit_ordre_fenetres.py ordre` (puis `evaluation`, `resume`) | `reports/s5/audit_ordre.json`, `fenetres.json` |
| S5 · par commande / apprenant | `python backend/scripts/metriques_secondaires.py` | `reports/s5/metriques_secondaires.json` |
| S5 · persistance | `bash backend/scripts/pg_local.sh` (PostgreSQL temporaire ; Linux ou Windows avec Git Bash) | 21 tests de bout en bout |
| S6 · évaluation des correctifs | `python -u backend/scripts/evaluer_s6.py --processus 2` (≈ 50 min ; `--essai` : contrôle de la chaîne hors protocole) | `reports/s6/` |
| S6 · diagnostic (post hoc) | `python backend/scripts/diagnostic_s6_post_hoc.py` | `reports/s6/diagnostic_post_hoc.json` |

## 5. Lancer le démonstrateur

```bash
uvicorn --app-dir backend/src pfa08.api.app:app --reload                                   # stockage en mémoire
PFA08_DSN=postgresql://user@localhost/pfa08 uvicorn --app-dir backend/src pfa08.api.app:app   # stockage PostgreSQL
```

| Route | Rôle |
| --- | --- |
| `POST /interactions` | Soumettre le code d'un exercice : correction isolée, mise à jour de la maîtrise (`requete_id` optionnel pour l'idempotence) |
| `GET /etat/{apprenant}` | Maîtrise par compétence et historique |
| `POST /recommandations` (`apprenant_id`, `politique`, `objectif`, `emission_id`) | Exercice suivant et sa justification, enregistrés une seule fois par `emission_id` (même émission renvoyée : même réponse ; autre demande sous le même identifiant : 409). Depuis le 17/12/2026 (S8, B3) |
| `GET /recommandations/{apprenant}?politique=P2` | **Dépréciée** (B3) : même résultat, mais enregistré à chaque appel ; gardée pour compatibilité |
| `GET /recommandations/{apprenant}?objectif=C05` | Objectif choisi par l'apprenant : exercice de cette compétence, prérequis proposés (non imposés), statut `objectif_atteint` une fois maîtrisée |
| `GET /recommandations/{apprenant}/apercu` | Même calcul (avec ou sans objectif), sans enregistrer la recommandation (écran de progression) |
| `GET /competences` | Référentiel (noms, noyau, prérequis), seuil de maîtrise et L0 |
| `GET /exercices?competence=C05`, `GET /exercices/{id}` | Énoncé et difficulté des exercices, **jamais** leurs tests ni leur solution |
| `POST /aide` | Aide citée tirée du tutoriel officiel de Python (RAG), ou abstention ; ne change pas la progression |
| `POST /comptes`, `POST /sessions` | Inscription (pseudonyme **unique**, à la casse près) et connexion ; renvoient un jeton de session (UI-1, 22/12/2026) |
| `POST /sessions/deconnexion`, `GET /moi`, `POST /moi/mot-de-passe`, `POST /moi/deconnexion-partout` | Déconnexion, profil, changement de mot de passe, fermeture de toutes les sessions |
| `GET /cours/C05` | Mini-cours de la compétence : étapes citées mot pour mot du tutoriel officiel (liste vide pour C19 et C20, absentes du tutoriel) ; sans session, sans effet sur la progression (COURS-1, 22/12/2026) |
| `POST /corrections`, `GET /corrections/{id}` | Correction d'un exercice (solution de référence) et exercices dont la correction a été vue ; l'exercice n'est plus compté et un **exercice similaire** est proposé : d'abord l'une des 3 variantes du même exercice (même question, autres noms et valeurs), puis un autre exercice de la compétence. Seule route qui renvoie une solution (CORR-1 et VAR-1, 22/12/2026, écart à valider par l'encadrant) |
| `POST /essais` | Exécute un code dans le bac à sable sans rien enregistrer (`compte: false`) |

Les données d'un **compte** (état, interactions, recommandations, aide) ne sont accessibles qu'avec sa session
(en-tête `Authorization: Bearer <jeton>`) : 401 sans session, 403 avec celle d'un autre compte. Le mot de passe
est haché (scrypt) et seule l'empreinte du jeton est conservée. Un identifiant sans compte garde le comportement
de S5 (scripts, tests).

L'API n'accepte les appels d'un navigateur que depuis l'interface apprenant (CORS) ; les origines autorisées,
les limites du bac à sable, le titre et la version sont dans `backend/configs/demonstrateur.yaml`.

### Application complète, de bout en bout (backend + interface apprenant)

Prérequis : Python 3.11 ou plus récent, Node.js 20.19 ou 22.12 et plus (exigence de Vite 8). Aucune donnée à
télécharger : le démonstrateur n'utilise que le référentiel et les 45 exercices de `backend/domain_model/exercises/`
(`echantillon_v0.yaml` et `banque_v1.yaml` : 3 par compétence du noyau, tous encore à relire par l'encadrant).

**Terminal 1 : l'API** (depuis la racine du dépôt, environnement de la §3 activé)

```bash
pip install -r backend/requirements.txt                      # une fois
PYTHONPATH=backend/src python backend/scripts/telecharger_modele_sens.py   # une fois : modèle de l'assistant (470 Mo)
uvicorn --app-dir backend/src pfa08.api.app:app              # API sur http://127.0.0.1:8000
```

**Terminal 2 : l'interface**

```bash
cd frontend
npm install                                                  # une fois
npm run dev                                                  # interface sur http://localhost:5173
```

**Parcours d'un apprenant**, dans le navigateur, à l'adresse http://localhost:5173 :

1. Accueil : « Créer un compte » (pseudonyme unique de 3 à 32 caractères : lettres sans accent, chiffres, `-`,
   `_` ; ni nom ni courriel ; mot de passe d'au moins 8 caractères), ou « Se connecter ». Un pseudonyme déjà pris
   est refusé : chacun a son propre carnet et sa propre session.
2. Mini-cours : avant chaque exercice, un court cours animé de sa compétence (le code s'écrit, la phrase du tutoriel
   s'affiche ; lecture, pause, vitesse), puis « Commencer l'exercice », ou « Passer le cours ».
   Exercice : le tuteur affiche l'exercice recommandé (pour un nouvel apprenant, `EX-C01-01`, variables),
   son énoncé et « Pourquoi cet exercice ? », une raison dite en mots (le calcul P2 reste dépliable).
3. Écrire le code dans l'éditeur, puis « Soumettre » : le backend l'exécute dans son bac à sable et affiche
   « Réussi ! » ou « Pas encore », avec la maîtrise mise à jour par BKT.
4. « Exercice suivant » : nouvelle recommandation, calculée sur la maîtrise mise à jour. Bloqué, l'apprenant peut
   « Voir la correction » : l'exercice n'est alors plus compté, et il valide la notion sur un exercice similaire
   (une variante : même question, autres noms et autres valeurs ; recopier la correction ne passe pas ses tests).
5. Progression : la carte des compétences du noyau, une barre par compétence (le trait vertical marque le seuil
   de maîtrise, 95 %) et la justification de la recommandation en cours. La session est gardée par le navigateur
   (12 h) ; « Se déconnecter » dans le menu du compte la ferme.
6. Objectif (facultatif) : sur la carte, toucher une compétence puis « Travailler cette compétence ». Le tuteur
   donne alors un exercice de cette compétence et propose, sans l'imposer, de consolider d'abord jusqu'à 3
   prérequis encore fragiles (« Faire cet exercice », puis « Revenir à l'objectif »). « Laisser le tuteur
   choisir » revient au choix automatique.
7. Profil : le compte (date de création, sessions ouvertes), l'objectif, le changement de mot de passe et
   « Se déconnecter partout ».
8. Assistant : le bouton « Assistant » (en bas à droite, ou Alt + A) ouvre l'aide sur tous les écrans ;
   « Épingler » le garde ouvert à côté du travail. Il répond par l'extrait du tutoriel le plus proche de la
   question, avec son exemple.
9. Thème : le bouton ☾ / ☀ de l'en-tête passe en mode sombre ou clair ; le choix est gardé par le navigateur
   (sans choix, le thème suit celui du système).

Tests de l'interface : `npm run tester` (Vitest) et `npm run verifier` (types), dans `frontend/`.

Le parcours a été testé de bout en bout le 11/12/2026, puis le 13/12/2026 avec la banque complétée et l'objectif ;
protocole et résultats observés dans `docs/test_parcours_apprenant.md`.

| Problème | Cause probable |
| --- | --- |
| « API injoignable à http://127.0.0.1:8000 » | Le terminal 1 n'est pas lancé, ou l'API écoute sur un autre port (`VITE_URL_API` dans `frontend/.env.development`) |
| Erreur CORS dans la console du navigateur | L'interface tourne sur une autre adresse que `localhost:5173` : l'ajouter à `cors.origines_autorisees` de `backend/configs/demonstrateur.yaml` |
| `Port 5173 is already in use` | Une autre instance de Vite tourne ; le port est fixe, car c'est lui qu'autorise le CORS |
| Une solution juste comptée « Pas encore » avec « temps dépassé » | Machine très chargée : la limite de 5 s du bac à sable est dépassée (`bac_a_sable.delai_s`, même fichier) |

Les données de l'apprenant restent en mémoire et disparaissent à l'arrêt de l'API, sauf avec PostgreSQL
(`PFA08_DSN`, ci-dessus). Détails de l'interface : `frontend/README.md`.

L'exécution du code des apprenants est isolée (processus séparé, limites de temps et de mémoire) ; c'est
suffisant pour un prototype, pas pour un usage réel, qui demandera un conteneur sans réseau.

## 6. Organisation du dépôt

```
backend/                tout le Python
  configs/              toutes les constantes : graines, bornes, grilles, seuils (data, kt, dkt, recommandation,
                        demonstrateur : API, CORS, bac à sable)
  domain_model/         référentiel (competences.yaml), graphe (prerequis.yaml), scénarios de contrôle,
                        exercises/ (45 exercices réels, v0 + v1, + banque de contrôle synthétique)
  src/pfa08/
    chemins.py          les deux racines : backend/ (configs, domain_model, sql) et racine du dépôt (reports, data, docs)
    data/               audit, nettoyage, partition d'ASSISTments
    domain_model/       graphe de prérequis, exécution isolée des soumissions
    knowledge_tracing/  K0a, K0b, BKT, DKT, mise à jour pas à pas, règle de maîtrise et configurations (S6)
    recommendation/     politiques P0-P2 (R0-R2 en S5), scénarios S5 et S6, apprenant simulé, campagne S6
    evaluation/         métriques, bootstrap apparié par apprenant, décision et diagnostic S6
    tuteur/             service du démonstrateur : correction → mise à jour BKT → recommandation ; banque, objectif
    api/                couche web seule : app.py, routes/ (un fichier par groupe), contrats, persistance
  scripts/              un script par expérience (voir §4) ; rejeu.sh enchaîne S2 → S5 (S6 : evaluer_s6.py)
  tests/                361 tests (dont 21 PostgreSQL)
  sql/schema.sql        schéma PostgreSQL (8 tables)
  requirements.txt      versions figées (requirements-lock.txt : environnement complet du rejeu) ; pytest.ini
frontend/               interface apprenant (React + Vite + TypeScript) ; parle au backend uniquement par l'API
  src/api/, src/types/  client HTTP et types recopiés de api/contrats.py
  src/pages/            accueil, exercice, progression ; src/components/ : éditeur, barres, justification
  .env.development      URL de l'API (VITE_URL_API)
reports/              toutes les sorties chiffrées et les figures citées dans les rapports
docs/                 voir §7
data/splits/          manifestes de partition (versionnés) ; data/raw/ et data/processed/ ne le sont pas
notebooks/            notebook Colab de rejeu
```

> **Chemins avant le 11/12/2026.** Jusqu'au commit `4ce845b`, le Python était à la racine (`src/`, `scripts/`,
> `tests/`, `configs/`, `domain_model/`, `sql/`). Les rapports n° 1 à 6, les protocoles scellés et les anciennes
> entrées du journal citent ces chemins, valables à leurs commits ; la table de correspondance est dans
> `docs/journal_decisions.md`.

## 7. Documents de référence

| Fichier | Contenu |
| --- | --- |
| `docs/note_bkt.md` | Équations de BKT (convention avant / après réponse) et deux séquences calculées à la main |
| `docs/architecture.md` | Modules, flux d'une interaction, schéma de données, contrats d'API |
| `docs/protocole_s5.md` | Décisions scellées avant les expériences de S5 |
| `docs/protocole_s6.md` | Protocole scellé de S6 (correctifs de la surestimation de la maîtrise), avec `backend/domain_model/scenarios_s6.yaml` et `backend/configs/evaluation_s6.yaml` |
| `docs/rejeu.md` | Rejouer la chaîne, valeurs attendues, distinction estimation directe / bootstrap |
| `docs/journal_decisions.md` | Chaque décision de méthode, datée, avec sa justification et sa preuve |
| `docs/grille_relecture_*.csv` | Grilles de relecture du graphe (22 arcs) et des exercices (6 de S2 ; 39 de la banque v1 dans `grille_relecture_exercices_v1.csv`), à remplir par l'encadrant |

## 8. Règles de méthode suivies

- **Partition par apprenant** : un élève est entièrement dans l'entraînement, la validation ou le test.
- **Causalité** : la prédiction de la réponse *t* n'utilise que les réponses précédentes ; une commande
  rattachée à plusieurs compétences est prédite d'un bloc, depuis le même état. Des tests le vérifient.
- **Sélection sur la validation uniquement** ; le test d'ASSISTments, déjà consulté en S3 et S4, ne sert
  plus à aucune décision.
- **Incertitude** : intervalles de confiance par bootstrap sur les apprenants ; estimation directe et
  moyenne bootstrap toujours distinguées.
- **Critères avant le code** : les scénarios de recommandation ont été versionnés dans un commit antérieur
  à l'implémentation (`5f95fa6` puis `6656bf6`).

## 9. Repères dans l'historique

| Commit | Contenu |
| --- | --- |
| `23fc211` | Contenu d'un autre projet déposé par erreur ; remplacé au commit suivant (conservé pour garder les identifiants cités dans les rapports) |
| `a8353b7` | État de clôture S4 (note de clôture S4) |
| `5f95fa6` | S5 : protocole scellé et scénarios, sans code de recommandation |
| `6656bf6` | S5 : recommandation, persistance, audits |
| `6bd41a3` | S5 : état cité dans le rapport n° 5 |
| `59cc427` | S6 : protocole, scénarios et paramètres scellés, sans code de correctif |
| `67c1812` | S6 : code de l'évaluation, état exécuté une seule fois |
| `01f0852` | S6 : résultats et diagnostic post hoc |
| `72648b2` | S7 : déplacement du Python sous `backend/` (aucun contenu modifié) |
| `8632cdd` | S8, A5 : protocole S7 scellé, sans code de règle |
| `ad8fef2` | S8, B2 : incidents de correction, sans mise à jour BKT |
| `f7a5f95` | S8, B3 : états versionnés, `POST /recommandations` idempotent |
| `d196394` | S8, B4 : tests du correctif (a) |

## Données

ASSISTments 2009-2010 Skill Builder, édition « originale » (Feng, Heffernan et Koedinger, 2009),
téléchargée depuis le dépôt public `CAHLR/pyBKT-examples`. Les identifiants d'élèves sont ceux,
pseudonymisés, du jeu public ; aucune donnée d'élève de l'EMSI n'est présente dans ce dépôt.
