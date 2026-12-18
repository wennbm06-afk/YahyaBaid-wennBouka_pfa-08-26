# Suivi S8 — clôture des actions critiques E1 à E4, puis corrections autorisées

Rôle : point de reprise du travail de S8. Une ligne par étape, mise à jour à la fin de CHAQUE étape (état,
commit, preuve, date). En cas de perte de contexte, repartir de ce fichier, puis de `docs/journal_decisions.md`.
Cadre : expertise S7 du 15/12/2026 (validation partielle) : clore de façon vérifiable E1 à E4 AVANT tout
nouveau développement substantiel de l'interface ou du RAG ; seuls l'affichage des limites et les corrections
indispensables sont autorisés en attendant.

États possibles : à faire · en cours · en attente (information ou validation du binôme) · fait (validé et commité).

## Étapes

| N° | Objectif | État | Commit | Preuve | Date |
|---|---|---|---|---|---|
| 0 | Lecture du dépôt, état des tests, état de E1 à E4, plan de A1 ; création de ce fichier | fait (validé le 16/12) | `0dba9bc` | `pytest` : 218 réussis, 7 ignorés (PostgreSQL) ; `npm test` absent ; `tsc --noEmit` sans erreur ; empreintes de `reports/s5/` et `reports/s6/` identiques avant / après (18 fichiers) | 16/12/2026 |
| A1 | E2 (1/2) : arbitrages des expertises S6 (§5.3) et S7 (§5.6) au journal ; correction des chiffres de doublons de S2 dans le README | fait (validé, poussé le 16/12) | `0dba9bc` | journal : 3 entrées du 16/12 (S6 §5.3, S7 §5.6 avec rectification de l'entrée du 07/12, README) ; README ligne S2 ; chiffres vérifiés dans `reports/audit/` ; `pytest` : 218 réussis, 7 ignorés ; empreintes de `reports/s5/` et `reports/s6/` identiques | 16/12/2026 |
| A2 | E2 (2/2) : dossier de relecture des arcs (`docs/dossier_arcs_r8.md`, grille CSV) et test du graphe rejouable ; dossier de la banque v1 (`docs/dossier_banque_v1.md`) | fait (validé, poussé le 16/12) | `78458ef` | dossier des 32 arcs + `docs/grille_relecture_arcs_r8.csv` (32 lignes, colonnes de décision vides, conservées si on régénère) ; `backend/tests/test_revue_r8.py` : 18 réussis (acyclicité, noyau accessible, chemins réalisables, repli « aucun_candidat » pour P0, P1, P2) ; dossier banque : 39/39 solutions passent, 8/8 contournements passent les tests actuels, 8/8 règles AST candidates les écartent ; `pytest` : 236 réussis, 7 ignorés ; empreintes de `reports/s5/` et `reports/s6/` identiques ; grilles de S5 et v1 inchangées | 16/12/2026 |
| A3 | E3 : les 7 tests PostgreSQL exécutés (0 ignoré), tests manquants proposés puis ajoutés, journal complet dans `reports/rejeu/` | fait (validé, poussé le 16/12) | `0d871df` + journal final | passage 1 : 6 réussis, 1 échoué (test de migration, base partagée) ; corrections validées (base réservée, `pg_local.sh` réparé) ; 5 tests ajoutés (validés le 16/12, reprise par coupure des connexions) ; passage 2 via `pg_local.sh` : **12 réussis, 0 ignoré, 0 échoué** ; suite ordinaire : 236 réussis, 12 ignorés ; empreintes de `reports/s5/` et `reports/s6/` identiques ; journaux `reports/rejeu/s8_a3_postgresql/01_passage_initial.txt`, `02_passage_apres_corrections.txt` et `03_passage_final.txt` (révision `0d871df`, aucun fichier modifié : 12 réussis) | 16/12/2026 |
| A4 | E1 : `backend/scripts/archiver.py` (archive autonome, inventaire SHA-256, contrôle à deux niveaux), instantanés de l'API, `docs/pv_rejeu.md` non signé | fait (validé le 16/12) ; **niveau 2 non exécuté** (accord et machine à fixer, point ouvert 4) | `5e8bd82` | archive de `4ce845b` : 175 fichiers intègres ; empreintes historiques 34 identiques, 1 différente expliquée (S6), 2 absentes (données) ; archive de `7a69831` : 266 fichiers intègres, même bilan historique ; tolérances fixées avant régénération (`backend/configs/rejeu.yaml`) ; outil de niveau 2 vérifié à blanc (36 sorties supprimées puis 0 écart après recopie) ; instantané API : 38 appels + OpenAPI, rejoué : 0 écart ; `tests/test_rejeu.py` : 10 réussis | 16/12/2026 |
| A5 | E4 : protocole S7 (`docs/protocole_s7.md`, `configs/evaluation_s7.yaml`) montré au binôme, puis scellé ; aucun code de correctif avant | fait (validé et scellé le 16/12, poussé) | commit « S8, A5 » | 7 valeurs validées par le binôme avant scellement ; commit de scellement sans code de règle ; YAML lu sans erreur ; aucune décision R8 au scellement | 16/12/2026 |
| B1 | Encart de limites dans l'interface ; probabilité prévue, connaissance estimée et décision affichées séparément ; arrondi à l'affichage seulement | fait, validé par le binôme | 248bb66 | encart sur tous les écrans ; décision servie par l'API (2 champs ajoutés) ; instantané API repris : 14 écarts, tous des ajouts (`reports/rejeu/api/ecarts_b1.txt`), puis 0 ; `pytest` : 248 réussis, 12 ignorés ; `pg_local.sh` : 12 réussis ; `tsc --noEmit` et `npm run build` sans erreur ; empreintes identiques ; pas de vérification visuelle dans un navigateur | 16/12/2026 |
| B2 | Incidents de correction distingués ; incident technique sans mise à jour BKT, horodaté, rejouable | fait, validé par le binôme | ad8fef2 | 5 verdicts ; incidents dans `incident_correction` sans écriture BKT ; rejeu contrôlé (même code, sinon 409) ; marqueur forgeable remplacé par un jeton ; instantané API : 10 écarts, tous des ajouts (`reports/rejeu/api/ecarts_b2.txt`), puis 0 ; `pytest` : 270 réussis, 14 ignorés ; `pg_local.sh` : 14 réussis ; `tsc --noEmit` et `npm run build` sans erreur ; empreintes identiques ; pas de vérification visuelle dans un navigateur | 16/12/2026 |
| B3 | Intégrité de l'état et de l'API : versionnement des états, transaction atomique, aperçu sans effet prouvé, `POST /recommandations` idempotent, liste blanche | fait, validé par le binôme | f7a5f95 | états versionnés (migration, ajout seul) ; aperçu : tables et séquences identiques après 70 appels dont 40 simultanés ; POST idempotent (8 envois simultanés = 1 ligne), 409, GET déprécié ; liste blanche sur réponses, erreurs, journaux, documentation, frontend ; instantané API 38 → 42 appels, écarts tous des ajouts (`reports/rejeu/api/ecarts_b3.txt`), puis 0 ; `pytest` : 283 réussis, 18 ignorés ; `pg_local.sh` : 18 réussis ; `tsc --noEmit` et `npm run build` sans erreur ; empreintes identiques ; pas de vérification visuelle dans un navigateur | 17/12/2026 |
| B4 | Tests du correctif (a) : état importé, repli de difficulté, persistance de la preuve, changement de politique, migration | fait, validé par le binôme | d196394 | règle (a) passée en paramètre facultatif du tuteur, démonstrateur inchangé (K_ref) ; 18 tests sans base (`test_correctif_a_b4.py`) et 3 PostgreSQL (`test_persistance_b4.py`) ; limite documentée : compétence sans exercice de difficulté ≥ 2 jamais déclarée sous (a), aucune dans la banque actuelle ; `pytest` : 301 réussis, 21 ignorés ; `pg_local.sh` : 21 réussis ; instantané API : 42 appels, 0 écart ; empreintes identiques ; machine saturée : 2 tests d'A3 et 1 de B2 en échec au premier passage (incident technique), réussis au second | 18/12/2026 |
| C1 | E5 : campagne unique du protocole S7 (durée à accorder) | fait, validé par le binôme ; blocage E1-E4 levé par le binôme le 18/12 | 58c24bf (code) + commit des résultats | campagne exécutée une fois le 18/12 (1 h 28) : contrôles V1 300/300, V2 135/135, V3 100 %, veto 100 % ; **verdict nuisible** : ΔFM +0,67 [+0,42 ; +0,93] à 98,33 % ; Δprécision +0,0027 ; ΔMR +0,077 ; grille non stable (12/18) ; sorties `reports/s7/` ; démonstrateur inchangé (K_ref) | 18/12/2026 |
| C2 | Mode « ordre des prérequis » candidat, versionné, comparé (campagne séparée) | bloqué (E1 à E4) | — | — | — |
| C3 | E6 : protocole R11 préparé, aucun recueil | bloqué (E1 à E4) | — | — | — |
| D | RAG (E7, S9–S10), nouvelles fonctions d'interface : interdits ; bac à sable renforcé (E8) : plan seulement | interdit pour l'instant | — | — | — |

## État de E1 à E4 dans le dépôt (constaté le 16/12/2026, avant toute modification)

| Action | Constat | Ce qui manque |
|---|---|---|
| E1 — archive autonome et PV | `reports/rejeu/` contient le rejeu du 23/11 (journaux 00 à 09, `empreintes.csv`, `comparaison_empreintes.csv`, `environnement.txt`) ; `backend/requirements-lock.txt` et `frontend/package-lock.json` existent. Aucun script d'archive, aucun `docs/pv_rejeu.md`, aucun instantané de l'API versionné (celui des 38 appels de l'étape 2 n'est pas dans le dépôt) | Tout l'objet de A4 |
| E2 — arbitrages et dossier R8 | Aucun arbitrage des expertises S6 ni S7 au journal ; les colonnes de décision de `docs/grille_relecture_arcs.csv`, `grille_relecture_exercices.csv` et `grille_relecture_exercices_v1.csv` sont vides. La grille des arcs ne couvre que les **22 arcs obligatoires**, alors que le graphe en compte **32** (22 obligatoires, 8 recommandés, 2 d'approfondissement) | A1, puis A2 (dossier pour les 32 arcs) |
| E3 — tests PostgreSQL | (constat initial du 16/12, avant A3) 7 tests dans `backend/tests/test_persistance.py`, ignorés faute de `PFA08_TEST_DSN` ; `backend/scripts/pg_local.sh` démarre un serveur temporaire (bash). **Constat : PostgreSQL 18.6 est installé sur ce poste** (`C:\Program Files\PostgreSQL\18\bin` : `initdb`, `pg_ctl`, `psql`) ; Docker Desktop est installé mais son service ne tournait pas | A3 |
| E4 — protocole S7 | Aucun `docs/protocole_s7.md` ni `configs/evaluation_s7.yaml` | A5 |

## Décisions et informations reçues de l'équipe

| Date de réception | Information | Source | Où elle est consignée |
|---|---|---|---|
| 16/12/2026 | Expertise S6 rendue le 08/12/2026 ; expertise S7 rendue le 15/12/2026, note 14/20, validation **partielle** ; condition : clore E1 à E4 de façon vérifiable avant tout développement substantiel de l'interface ou du RAG | Consigne du binôme (message du 16/12) ; les documents d'expertise ne sont pas dans le dépôt | ce fichier ; journal à l'étape A1 |
| 16/12/2026 | Arbitrages S6 (Q1 à Q6) et S7 (Q1 à Q5), texte fourni par le binôme | Consigne du binôme (message du 16/12) | à reporter au journal à l'étape A1 |
| 16/12/2026 | Rejeu du PV : **10/12/2026, révision `4ce845b`**, date retenue par le binôme (« la plus correcte » : `4ce845b` est la révision courante du 07/12, 16:47 UTC, jusqu'au déplacement du 11/12). **Aucun journal de ce rejeu dans le dépôt** : le seul rejeu journalisé est celui du 23/11/2026 (`reports/rejeu/environnement.txt`). À présenter comme tel dans le PV (A4) | Décision du binôme (message du 16/12) | ce fichier ; PV à l'étape A4 |
| 16/12/2026 | Rapport n° 7 : le binôme a modifié sa version ; la copie de travail `docs/rapport_avancement_7.md` (brouillon du 15/12) n'est pas la version remise et n'est pas commitée | Message du binôme (16/12) | ce fichier |
| 16/12/2026 | Arbitrages S6 (Q1 à Q6) et S7 (Q1 à Q5) reportés au journal (3 entrées du 16/12) ; l'entrée du 07/12 est rectifiée : aucune décision R8 n'a été rendue | Étape A1 | `docs/journal_decisions.md` |

## Points ouverts (questions au binôme)

1. Rapport n° 7 : verser dans le dépôt la version remise (et non le brouillon du 15/12) ? L'entrée du journal du
   15/12, qui décrivait ce brouillon, a été supprimée le 16/12 à la demande du binôme.
2. Les expertises S6 et S7 ne sont pas dans le dépôt : faut-il les y verser (PDF ou texte), pour que le journal
   puisse citer leurs paragraphes (§5.3, §5.6) ?
3. Remise des dossiers A2 à l'encadrant : sous quelle forme (dépôt, PDF, impression) et à quelle date ? Les
   décisions s'inscrivent dans `docs/grille_relecture_arcs_r8.csv` et `docs/grille_relecture_exercices_v1.csv`.
4. Archive de `4ce845b` pour le PV : où la conserver (elle n'est pas versionnée : 5,5 Mo) ?
   Le niveau 2 (rejeu d'environ 35 min, Linux, données brutes à télécharger) : accord et machine ?
