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

## Correspondance des noms de politiques (S6, 03/12/2026)

| Nom en S5 (protocole, scénarios, rapport n° 5, `reports/s5/`) | Nom depuis S6 (code, API, base, rapports suivants) | Politique |
|---|---|---|
| R0 | P0 | Tirage uniforme d'un exercice candidat (référence naïve) |
| R1 | P1 | Compétence de maîtrise la plus faible, exercice à la difficulté cible |
| R2 | P2 | Score besoin x préparation x diversité, exercice à la difficulté cible |

Les mentions « Expertise R1 », « Expertise R2 », etc. de ce journal et du code désignent les recommandations
de l'encadrant ; elles ne sont pas concernées par ce renommage.
