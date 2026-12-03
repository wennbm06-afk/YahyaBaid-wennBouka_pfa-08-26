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

## Correspondance des noms de politiques (S6, 03/12/2026)

| Nom en S5 (protocole, scénarios, rapport n° 5, `reports/s5/`) | Nom depuis S6 (code, API, base, rapports suivants) | Politique |
|---|---|---|
| R0 | P0 | Tirage uniforme d'un exercice candidat (référence naïve) |
| R1 | P1 | Compétence de maîtrise la plus faible, exercice à la difficulté cible |
| R2 | P2 | Score besoin x préparation x diversité, exercice à la difficulté cible |

Les mentions « Expertise R1 », « Expertise R2 », etc. de ce journal et du code désignent les recommandations
de l'encadrant ; elles ne sont pas concernées par ce renommage.
