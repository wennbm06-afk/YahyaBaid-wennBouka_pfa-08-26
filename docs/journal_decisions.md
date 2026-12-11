# Journal des décisions et des expériences

| Date | Décision / expérience | Justification | Preuve |
|---|---|---|---|
| S1 | Matière : initiation Python, référentiel 20 compétences | Cadrage encadrant | Rapport n°1 |
| S2 | Corpus principal : ASSISTments 2009-2010, édition **originale** (525 534 lignes), SHA-256 fixé | Expertise S1 §5.3 ; ne pas mélanger les éditions | `configs/data.yaml`, `reports/audit/provenance.json` |
| S2 | EdNet reporté (extension éventuelle) | Expertise §5.3 : pas de fusion de corpus | — |
| S2 | Nettoyage : skill_id manquant supprimé ; original = 1 ; dédoublonnage (order_id, skill_id) ; tri (user_id, order_id) | Doublons connus de l'édition originale ; étayage hors suivi | `reports/audit/journal_nettoyage.csv` |
| S2 | Interactions multi-compétences conservées (une ligne par compétence) | Pratique standard BKT par compétence ; limite signalée | `audit_nettoye.json` (44 974 ordres) |
| S2 | Partition 70/15/15 par apprenant, graine 42 | Expertise §5.4 | `data/splits/*.csv`, `tests/test_data.py` |
| S2 | Graphe typé (obligatoire / recommandée / approfondissement) ; C07→C08 et C07→C09 passent en « recommandée » | Expertise §3.3 | `domain_model/prerequis.yaml` |
| S2 | Règle : seul un arc obligatoire ET validé bloque | Expertise R2 | `graph.prerequis_bloquants` |
| S2 | Noyau expérimental de 15 compétences ; C10, C14, C15, C17, C18 en extension | Expertise §5.1 et R1 | `competences.yaml` |
| S2 | Exécution isolée par sous-processus + limites ; conteneur requis avant usage réel | Expertise R11 | `sandbox.py`, `tests/test_exercices.py` |
| S3 | Convention BKT prior/posterior unique, exemples à la main | Expertise §3.4, §5.5, R5 | `docs/note_bkt.md`, `tests/test_bkt.py` |
| S3 | Sélection sur validation par log-loss : K0b C = 1 ; BKT g_max = s_max = 0,5 | Hyperparamètres jamais réglés sur test | `reports/*/..._grille_validation.csv` |
| S3 | Test évalué une seule fois ; IC95 par bootstrap sur les apprenants (B = 300) | Interactions d'un apprenant non indépendantes | `reports/bkt/bootstrap_ic95.json` |
| À décider avant S7 | LLM local ou API | Expertise §5.9 : reproductibilité d'abord | — |
| S4 | Expertise S2-S3 : K0b référence officielle ; K0a et BKT conservés | Avis de l'encadrant (17/11/2026) | `reports/resultats_s4.json` |
| S4 | DKT au niveau de l'événement (commande) : prédiction de toutes les compétences d'une commande depuis l'état antérieur commun, mise à jour après | Risque « réutilisation d'une réponse » (expertise §4) | `src/pfa08/knowledge_tracing/dkt.py`, `tests/test_dkt.py` |
| S4 | Protocole DKT figé avant le test ; grille cache {32, 64, 128} × lr {0,001 ; 0,003} sur log-loss de validation ; retenu cache 128, lr 0,003 | Recommandation 2 | `configs/dkt.yaml`, `reports/dkt/selection_dkt.json` |
| S4 | Test S3 déjà ouvert pour K0/BKT : consigné ; DKT évalué une seule fois sur ce test, aucun réglage dessus | Recommandation 2 | ce journal |
| S4 | Bootstrap : estimation directe retenue ; moyenne bootstrap et IC percentile publiés à part ; B = 2 000 | Expertise §3 et §5 | `src/pfa08/evaluation/bootstrap.py` |
| S4 | Explication « absence d'oubli » sur les longues séquences retirée (écart non significatif) | Expertise §3 | Rapport n° 4, §4.7 |
| S4 | Sensibilité multi-compétences en deux lectures (a) cibles mono, (b) exclusion totale, hyperparamètres figés | Expertise §5 | `reports/s4/sensibilite_b_mono.json` |
| S4 | Tests du graphe séparés : état livré (aucun blocage) / mode strict (simulation) | Expertise §3 | `tests/test_graph.py` |
| 30/11 | Clôture S4 : DKT sur 5 graines, configuration figée, aucune graine choisie sur le test | Expertise S4, R3 | `reports/dkt/graines.csv` |
| 30/11 | Protocole S5 scellé et scénarios S1-S8 versionnés AVANT les politiques (commit séparé) | Expertise S4, R4 et R7 | `docs/protocole_s5.md`, `domain_model/scenarios_recommandation.yaml` |
| S5 | Politiques R0, R1, R2 ; seuil de maîtrise 0,95 ; poids des arcs 1 / 0,5 / 0,25 fixés dans la configuration | Protocole S5 | `configs/recommandation.yaml` |
| S5 | Simulation : horizon 150 pas fixé a priori ; analyse à 400 pas ajoutée APRÈS lecture des résultats (exploratoire) | Horizon jugé trop court | `reports/s5/simulation*.json` |
| S5 | Tuteur oracle ajouté APRÈS la première exécution, comme contrôle de validité du simulateur | Distinguer échec du tuteur et défaut du simulateur | `simulation.py` |
| S5 | R2 non modifié malgré les résultats de simulation ; correctifs envisagés reportés en S6 sur scénarios nouveaux | Protocole scellé | Rapport n° 5 |
| S5 | PostgreSQL branché ; clé d'idempotence requete_id ; verrou par (apprenant, compétence) ; probabilités en DOUBLE PRECISION (REAL perdait de la précision) | Expertise S4, R9 | `src/pfa08/api/stockage.py`, `tests/test_persistance.py` |
| S5 | Ordre par order_id confirmé par le compteur opportunity_original (41 981 séquences concordantes) | Expertise S4, R5 | `reports/s5/audit_ordre.json` |
| S5 | Fenêtres 100 / 200 / 400 : aucun effet mesurable sur la validation ; configuration de 200 conservée | Expertise S4, R5 | `reports/s5/fenetres.json` |
| 03/12 | S6, étape 1 : politiques R0, R1, R2 renommées **P0, P1, P2** (voir la table de correspondance ci-dessous) ; le code et l'API refusent les anciens noms (erreur, ou 422 pour l'API), sans alias | L'encadrant numérote ses recommandations R1 à R13 : « R2 » désignait à la fois une politique et une recommandation de l'expertise. Un alias silencieux aurait gardé l'ambiguïté | `politiques.POLITIQUES`, `politiques.NOMS_S5`, `tests/test_recommandation.py`, `tests/test_api.py` |
| 03/12 | Fichiers de S5 inchangés : protocole, scénarios, `reports/s5/`, figure ; les scripts de S5 appellent le backend avec P0-P2 mais gardent les étiquettes R0-R2 dans leurs sorties | Les chiffres des rapports doivent rester recalculables à l'identique ; empreintes SHA-256 des sorties vérifiées identiques avant et après le renommage | `scripts/run_recommandation.py`, `scripts/run_simulation.py` |
| 03/12 | Schéma v3 : contrainte de la table recommandation sur P0-P2 ; migration idempotente `sql/migration_s6_politiques.sql`, appliquée par `initialiser()` après le schéma | `CREATE TABLE IF NOT EXISTS` laisserait l'ancienne contrainte dans une base créée en S5 | `sql/schema.sql`, `tests/test_persistance.py` |
| 03/12 | Protocole S6 scellé AVANT tout correctif : `docs/protocole_s6.md`, scénarios SC01-SC10 (nouveaux), `configs/evaluation_s6.yaml` (graines, horizon, configurations, seuils de décision) | Consigne de S5 : correctifs évalués sur des scénarios et des graines jamais utilisés ; critères chiffrés avant les résultats | `docs/protocole_s6.md`, `tests/test_protocole_s6.py` |
| 03/12 | Correctif (b) : a priori L0 = 0,1 ; T = 0,05 ; G = 0,3 ; S = 0,1, retenus par les critères analytiques C1-C4 (1 réussite -> prior ≤ 0,35 ; 5 ou 6 réussites pour 0,95 ; G ≤ 0,3, S ≤ 0,1 ; rien du simulateur ni d'ASSISTments) ; les 6 combinaisons calculées sont publiées | Choix indépendant de l'instrument d'évaluation, pour éviter un réglage sur le simulateur | protocole S6 §3.2 |
| 03/12 | Scénarios S6 : résultats connus avant scellement (déduits des définitions ou des calculs du §3.2) listés par configuration et exclus des preuves ; propriétés P1-P6 de S5 renommées G1-G6 (même contenu) | Transparence ; éviter la confusion avec les politiques P0-P2 | `domain_model/scenarios_s6.yaml` |
| 03/12 | Simulation S6 : critère principal P2, état livré, 400 pas (fixé a priori), 300 apprenants, graines 600 000 + 10 000 k + 3 i ; IC 98,33 % (Bonferroni, 3 contrastes) ; verdicts efficace / partiel / inefficace / nuisible ; veto G1-G6 | Protocole S6 §4-§5 | `configs/evaluation_s6.yaml` |
| 03/12 | Constat sur S5 (non modifié) : theta initial et réponses d'un apprenant tirés du même flux `Random(graine)` ; flux de la politique de l'apprenant i = flux des réponses de l'apprenant i + 1. Corrigé en S6 par l'espacement 3 des graines | Relu en préparant le protocole S6 ; S5 reste recalculable tel quel | `scripts/run_simulation.py`, `simulation.py` |
| 03/12 | S6, étape 3 : correctif (a) implémenté, sans évaluation. `RegleMaitrise` (knowledge_tracing/) : maîtrisée = prior ≥ 0,95 et, si exigé, ≥ 1 réussite à difficulté ≥ 2 sur la compétence, n'importe quand dans l'historique ; exercice sans métadonnées ignoré. Branchée dans `Recommandeur` (candidats, blocage strict, statut termine) et dans l'indicateur de fausse maîtrise du simulateur | Protocole S6 §3.1 et §4.1. Règle par défaut = S5 (seuil seul) : S5 et l'API (K_ref) inchangés, sorties de reports/s5 vérifiées identiques (SHA-256) | `src/pfa08/knowledge_tracing/regle_maitrise.py`, `tests/test_regle_maitrise.py` |
| 03/12 | S6, étape 4 : correctif (b) implémenté, sans évaluation. `charger_configurations` lit K_ref, K_a, K_b, K_ab dans le fichier scellé `configs/evaluation_s6.yaml` et valide les a priori (dans ]0, 1[, 1 − S > G) ; `Recommandeur` reçoit les a priori du suivi pour la maîtrise d'une compétence jamais observée (sinon L0 de S5 sous K_b) | Protocole S6 §3.2 ; aucune valeur en dur ; défaut = S5, sorties de reports/s5 vérifiées identiques (SHA-256) ; API inchangée (K_ref) | `src/pfa08/knowledge_tracing/configurations.py`, `tests/test_configurations.py` |
| 03/12 | S6, étape 5 (préparation, AUCUNE exécution de l'évaluation) : vérificateur des scénarios S6 (`scenarios_s6.py`, `scenarios.py` de S5 inchangé), campagne de simulation (`campagne_s6.py`), décision (`evaluation/decision_s6.py`), script mince `scripts/evaluer_s6.py` ; simulateur paramétré par g et s de l'apprenant (défaut S5) | Protocole S6 §2, §4, §5 ; sorties de reports/s5 vérifiées identiques (SHA-256) | `tests/test_scenarios_s6.py`, `tests/test_campagne_s6.py`, `tests/test_decision_s6.py` |
| 03/12 | Précision d'interprétation du protocole §5, fixée AVANT l'exécution : « nuisible » prime sur « partiel » (un correctif qui remplit une condition mais nuit sur l'autre indicateur est nuisible) ; si FM de K_ref vaut 0, la baisse relative n'est pas définie et la condition FM n'est pas remplie | Le tableau du §5 ne tranchait pas ces deux cas | `decision_s6.verdict`, `tests/test_decision_s6.py` |
| 03/12 | Mise en œuvre fixée avant l'exécution : partie B des scénarios évaluée pour P1 et P2 (politiques du veto) ; l'oracle ne dépendant ni de la configuration ni du mode, il est simulé une fois par apprenant et par variante ; arrêt avant toute simulation si un résultat `connu_avant_scellement` n'est pas retrouvé | Protocole §2 et §5 | `scripts/evaluer_s6.py` |
| 03/12 | Mode `--essai` du script : 2 apprenants par profil, 20 pas, graines hors protocole (base 900 000), SANS les scénarios scellés ; sortie `reports/s6_essai/` non versionnée | Contrôler la chaîne sans dévoiler la moindre donnée de l'évaluation | `scripts/evaluer_s6.py` |
| 03/12 | Évaluation unique S6 exécutée (commit 67c1812, 51 min) : résultats connus avant scellement tous retrouvés ; veto G1-G6 respecté par les 4 configurations. Analyse principale (P2, livre, 400 pas, 300 apprenants, IC 98,33 %) : **K_a inefficace** (ΔFM = 0, ΔMR = 0) ; **K_b partiel** (ΔFM = −3,61 [−4,31 ; −2,92], soit −28 % < 50 % requis ; ΔMR = +0,07 [+0,04 ; +0,11]) ; **K_ab partiel**, identique à K_b. Objectif du démonstrateur non atteint (MR = 0,82 sur 15 au mieux ; oracle 15 sur 15) | Protocole S6 §5, appliqué tel quel ; aucun paramètre réajusté | `reports/s6/resultats.json`, `reports/s6/console.txt` |
| 03/12 | **Post hoc** (ajouté après lecture des résultats ; aucun verdict modifié) : K_a ne diffère de K_ref que pour P0 (30 à 57 % des apprenants ; 31 corrigé en 30 le 07/12 : minimum 0,303), jamais pour P1 ni P2. Cause vérifiée analytiquement : P1 et P2 visent la difficulté 1 si m < 0,4 et au plus 2 si m < 0,7 ; une réussite depuis m < 0,7 porte le prior à au plus 0,943 (S5) ou 0,881 (prudents), sous 0,95 ; le seuil n'est donc franchi qu'après une réussite à difficulté ≥ 2, et la preuve de (a) est toujours déjà acquise. La règle (a) est redondante avec les paliers de difficulté pour P1 et P2 | Distinguer un défaut d'implémentation d'un vrai résultat : la règle agit bien dans les scénarios (SC01, SC06, SC07, SC08) | `evaluation/diagnostic_s6.py`, `scripts/diagnostic_s6_post_hoc.py`, `reports/s6/diagnostic_post_hoc.json` |
| 07/12 | Rapport d'avancement n° 6 rédigé (`docs/rapport_avancement_6.md`). Points du rapport n° 5 déclarés traités par le binôme : PV de rejeu (R2), protocole de collecte de traces (R11), grilles remplies par l'encadrant (R8), réponses aux 4 questions ; leur contenu n'est pas encore versionné (grilles à transcrire) | Consigne du binôme ; ne rien affirmer que le dépôt ne montre pas | `docs/rapport_avancement_6.md` |
| 11/12 | Construction de l'application, étape 1 : tout le Python passe sous `backend/` par `git mv` (`src/`, `scripts/`, `tests/`, `configs/`, `sql/`, `domain_model/`, `requirements*.txt`, `pytest.ini`) ; `reports/`, `data/`, `docs/`, `notebooks/` et `README.md` restent à la racine. Aucune logique modifiée, aucun contenu de `configs/` ni de `domain_model/` modifié | Séparer le backend de la future interface apprenant (`frontend/`). Les preuves restent là où les rapports les citent. `git mv` sans retouche dans le même commit : l'historique de chaque fichier reste suivi (`git log --follow`). Les fichiers scellés et ceux des empreintes de rejeu gardent leur contenu exact | table « Correspondance des chemins » ci-dessous ; empreintes SHA-256 de `reports/s5/` et `reports/s6/` identiques avant et après |
| 11/12 | Deux racines au lieu d'une : `RACINE_BACKEND` (`backend/` : configs, domain_model, sql) et `RACINE_PROJET` (racine du dépôt : reports, data, docs), définies une seule fois dans `backend/src/pfa08/chemins.py` et importées par l'API, les scripts et les tests (fin des `Path(__file__).parents[n]` recopiés) | Avant, chaque script recalculait une racine unique qui servait à la fois au code et aux preuves : après le déplacement, elle aurait pointé sur `backend/` pour `reports/`. Une source unique évite qu'un futur déplacement casse un chemin en silence. Le chemin du corpus dans `configs/data.yaml` (`data/raw/...`) est lu par rapport à `RACINE_PROJET`, sans modifier ce fichier | `pfa08/chemins.py` ; tests 126 réussis, 7 ignorés (PostgreSQL) |
| 11/12 | Anciens chemins conservés là où ils sont cités : rapports n° 1 à 6, protocoles scellés (`docs/protocole_s5.md`, `docs/protocole_s6.md`, `configs/evaluation_s6.yaml`, `domain_model/scenarios_s6.yaml`, `domain_model/scenarios_recommandation.yaml`) et entrées antérieures de ce journal. Ils restent valables à leurs commits (jusqu'à `4ce845b`) ; README, `docs/architecture.md`, `docs/rejeu.md`, `docs/note_bkt.md`, scripts shell et notebook passent aux nouveaux chemins | Un document scellé ou déjà remis ne se réécrit pas ; la table de correspondance suffit à retrouver chaque fichier | table ci-dessous |
| 11/12 | Notebook Colab : décomptes de tests remis à jour (52 → 126 tests réussis attendus ; 6 → 7 tests PostgreSQL), en plus des chemins | Le notebook datait de S4 : son contrôle « Tests passés » aurait échoué pour une raison sans rapport avec le code | `notebooks/PFA08_tester_les_scripts.ipynb`, cellules 2, 7, 8 et 21 |
| 11/12 | `CLAUDE.md` ajouté au `.gitignore` | Consigne du binôme : aucun fichier de consignes d'assistant dans le dépôt | `.gitignore` |
| 11/12 | Étape 2 : `api/app.py` découpé. Les routes passent dans `api/routes/` (un fichier par groupe : sante, interactions, etat, recommandations) ; la logique qu'elles contenaient (correction, mise à jour BKT, recommandation, enregistrement) passe dans un nouveau module métier `pfa08/tuteur/service.py`, qui n'importe ni `api/` ni FastAPI (contrat de stockage par protocole) ; `app.py` ne fait plus que créer l'application et brancher les routes | Règle de séparation : une route valide, appelle le métier, renvoie. Comportement figé avant le découpage par un instantané (19 appels × 2 applications + schéma OpenAPI) : 38 appels sur 38 identiques sur deux passages ; seule différence, les docstrings des routes apparaissent comme descriptions dans la documentation OpenAPI. Nom `tuteur/` choisi pour ne pas préempter `tutoring/` (RAG, S7-S8) | `api/routes/`, `tuteur/service.py` ; 126 tests réussis, 7 ignorés |
| 11/12 | Constat, sans modification : sous forte charge de la machine (mises à jour Windows, antivirus), le bac à sable dépasse sa limite de 5 s (`sandbox.executer`, valeur par défaut) ; une soumission correcte est alors comptée comme ratée (`timeout`). Observé aussi avec le code d'avant le découpage. Exécution d'un programme trivial mesurée entre 0,8 et 3,1 s sur ce poste | Ne rien affirmer sans preuve : l'écart vient de l'environnement, pas du découpage. Rendre la limite configurable (configs/) est proposé pour l'étape 3 | instantanés A/B ancien / nouveau code |

## Correspondance des noms de politiques (S6, 03/12/2026)

| Nom en S5 (protocole, scénarios, rapport n° 5, `reports/s5/`) | Nom depuis S6 (code, API, base, rapports suivants) | Politique |
|---|---|---|
| R0 | P0 | Tirage uniforme d'un exercice candidat (référence naïve) |
| R1 | P1 | Compétence de maîtrise la plus faible, exercice à la difficulté cible |
| R2 | P2 | Score besoin x préparation x diversité, exercice à la difficulté cible |

Les mentions « Expertise R1 », « Expertise R2 », etc. de ce journal et du code désignent les recommandations
de l'encadrant ; elles ne sont pas concernées par ce renommage.

## Correspondance des chemins (séparation backend / frontend, 11/12/2026)

Les rapports d'avancement n° 1 à 6, les protocoles scellés et les entrées de ce journal antérieures au
11/12/2026 citent les anciens chemins : ils sont valables aux commits de ces documents (jusqu'à `4ce845b`).

| Ancien chemin (jusqu'à `4ce845b`) | Nouveau chemin |
|---|---|
| `src/pfa08/` | `backend/src/pfa08/` |
| `scripts/` | `backend/scripts/` |
| `tests/` | `backend/tests/` |
| `configs/` | `backend/configs/` |
| `domain_model/` (référentiel, graphe, scénarios, exercices en YAML) | `backend/domain_model/` |
| `sql/` | `backend/sql/` |
| `requirements.txt`, `requirements-lock.txt` | `backend/requirements.txt`, `backend/requirements-lock.txt` |
| `pytest.ini` | `backend/pytest.ini` |
| `reports/`, `data/`, `docs/`, `notebooks/`, `README.md` | inchangés |

| Ancienne commande | Nouvelle commande |
|---|---|
| `python -m pytest -q` (racine) | `cd backend` puis `python -m pytest -q` |
| `python scripts/<script>.py` | `python backend/scripts/<script>.py` (depuis la racine ou depuis `backend/`) |
| `bash scripts/rejeu.sh`, `bash scripts/pg_local.sh` | `bash backend/scripts/rejeu.sh`, `bash backend/scripts/pg_local.sh` |
| `cd src` puis `uvicorn pfa08.api.app:app` | `uvicorn --app-dir backend/src pfa08.api.app:app` |

Les mentions courtes du code et des documents, comme `knowledge_tracing/regle_maitrise.py`, se lisent
désormais sous `backend/src/pfa08/`.
