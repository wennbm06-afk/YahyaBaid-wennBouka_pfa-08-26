# Document d'architecture — v1 (S2)

## 1. Modules et responsabilités

| Module (`backend/src/pfa08/`) | Rôle | État S3 |
|---|---|---|
| `chemins.py` | Racines du dépôt : `backend/` (configs, domain_model, sql) et racine du projet (reports, data, docs) | Ajouté le 11/12/2026 (séparation backend / frontend) |
| `domain_model/graph.py` | Référentiel, graphe typé, vérifications, compétences accessibles | Réalisé, testé |
| `domain_model/sandbox.py` | Exécution isolée des soumissions (processus, -I, timeout, limites CPU/mémoire) | Réalisé, testé |
| `data/assistments.py` | Audit, nettoyage, partition par apprenant | Réalisé, testé |
| `knowledge_tracing/baselines.py` | K0a statique, K0b régression logistique causale | Réalisé, testé |
| `knowledge_tracing/bkt.py` | K1 BKT (convention prior/posterior unique) | Réalisé, testé |
| `knowledge_tracing/dkt.py` | K2 DKT compact (PyTorch) | S4 |
| `knowledge_tracing/regle_maitrise.py` | Décision « maîtrisée » : seuil, plus preuve sur un exercice difficile (correctif (a)) | S6, testé ; paramètre facultatif du tuteur depuis B4 (17/12/2026), non activé par le démonstrateur (K_ref) |
| `knowledge_tracing/configurations.py` | Configurations du suivi S6 (a priori BKT + règle), lues dans `backend/configs/evaluation_s6.yaml` | S6, testé ; non activé dans l'API |
| `recommendation/` | Politiques P0–P2 (R0–R2 en S5, renommées en S6), scénarios de contrôle, simulateur indépendant | Réalisé en S5, testé |
| `tutoring/` | Assistant RAG | S7–S8 |
| `tuteur/service.py` | Orchestration du démonstrateur : correction avec isolation par processus → mise à jour BKT persistée → recommandation (configuration K_ref) | Extrait des routes le 11/12/2026, comportement identique |
| `tuteur/catalogue.py` | Vues publiques du référentiel et des exercices (liste blanche : jamais de tests ni de solution) | Étape 3, 11/12/2026 |
| `tuteur/banque.py` | Banque du démonstrateur : réunion des fichiers listés dans `configs/demonstrateur.yaml` (v0 + v1, 45 exercices), identifiants uniques, version de chaque fichier gardée | 13/12/2026 |
| `tuteur/objectif.py` | Objectif choisi par l'apprenant : exercice de l'objectif par la politique demandée sur une banque restreinte, prérequis du chemin non maîtrisés proposés (score P2) ; `politiques.py` n'est pas modifié | 13/12/2026 |
| `api/app.py`, `api/routes/`, `api/dependances.py` | Création de l'application, CORS ; un fichier par groupe de routes (sante, interactions, etat, recommandations, competences, exercices), sans logique métier | Découpé le 11/12/2026 ; competences et exercices : étape 3 |
| `api/contrats.py`, `api/stockage.py` | Contrats pydantic, persistance | PostgreSQL branché en S5 (reprise, idempotence, verrou) ; mémoire si PFA08_DSN absent |

## 2. Flux d'une interaction

1. `POST /interactions` reçoit `SoumissionReponse` (apprenant, exercice, code).
2. Le module de suivi lit L_t^- et calcule **p_t avant correction**.
3. `sandbox.executer` corrige le code contre les tests de l'exercice → `statut_execution` et verdict (S8, B2) :
   correct, incorrect ou temps dépassé (suite du flux) ; erreur du correcteur ou incident technique : incident
   horodaté dans `incident_correction`, **aucune** mise à jour BKT, rejeu possible avec la même requête et le même code.
4. Posterior L_t^+ puis transition L_{t+1}^- ; une ligne est **ajoutée** à `etat_maitrise` (jamais écrasée).
5. (S5) Le moteur de recommandation lit les états de maîtrise + graphe → `Recommandation` avec justification.
6. (S7) Sur demande, `DemandeAide` → RAG → `ReponseAide` (citations, abstention).

Les chemins « suivi + recommandation » et « explication RAG » restent séparés pour être évalués indépendamment.

## 3. Schéma de données

Voir `backend/sql/schema.sql` (8 tables, validé sur PostgreSQL). Les traces ASSISTments ne sont pas chargées dans la base : elles servent uniquement à l'évaluation hors ligne.

## 4. Contrats d'API

| Route | Entrée | Sortie | État |
|---|---|---|---|
| `GET /sante` | — | statut, nb d'exercices | Réalisé |
| `POST /interactions` | `SoumissionReponse` (+ `requete_id` d'idempotence) | `ResultatInteraction` (correct, statut, verdict, `EtatMaitrise` avec `config_bkt` et `version_correcteur`, ou incident) | Réalisé, persisté (S5) ; verdicts et incidents (B2) ; état versionné (B3) |
| `GET /etat/{apprenant}` | — | maîtrise par compétence, historique | Réalisé (S5) |
| `POST /recommandations` | `DemandeRecommandation` (apprenant, politique, objectif, `emission_id`) | `Recommandation` ; même émission : même réponse, une seule ligne enregistrée ; identifiant réutilisé pour une autre demande : 409 | 17/12/2026 (S8, B3) |
| `GET /recommandations/{apprenant}?politique=P2` (P0, P1, P2 ; R0–R2 refusés : 422) | — | `Recommandation` (statut, exercice, score, justification) | Réalisé, persisté (S5) ; **déprécié** le 17/12/2026 : enregistre à chaque appel |
| `GET /recommandations/{apprenant}/apercu?politique=P2` | — | `Recommandation`, identique à la route ci-dessus, **non enregistrée** | 12/12/2026 (écran de progression) |
| `…?objectif=C05` (les deux routes ci-dessus) | — | `Recommandation` avec `objectif`, `prerequis_proposes`, statut `objectif_atteint` ; 404 compétence inconnue, 422 hors noyau | 13/12/2026 |
| `GET /competences` | — | `ReferentielPublic` (compétences, noyau, prérequis, seuil, L0) | Étape 3, 11/12/2026 |
| `GET /exercices?competence=…`, `GET /exercices/{id}` | — | `ExercicePublic` (énoncé, difficulté ; jamais tests ni solution) | Étape 3, 11/12/2026 |
| `POST /aide` | `DemandeAide` | `ReponseAide` | Contrat figé, S7 |

### Interface apprenant (`frontend/`, étape 4, 11/12/2026)

Application React + Vite + TypeScript, séparée du backend : elle n'importe aucun fichier de `backend/` et
ne lui parle que par les routes ci-dessus (URL de l'API dans `frontend/.env.development`, variable
`VITE_URL_API`). Trois écrans : accueil (pseudonyme seul, gardé dans le navigateur), exercice recommandé
(énoncé, éditeur Monaco servi localement, soumission, résultat et mise à jour BKT), progression (barres de
maîtrise par compétence et justification de la recommandation). Depuis le 13/12/2026, l'apprenant peut choisir
un objectif sur la carte de progression ; le tuteur propose alors les prérequis à consolider, sans les imposer. `frontend/src/types/api.ts` recopie
`api/contrats.py` : un changement de contrat se reporte dans les deux fichiers.

## 5. Sécurité des exécutions

Prototype : processus séparé, `python -I`, répertoire temporaire vide, environnement minimal, timeout 5 s, RLIMIT_CPU 3 s, RLIMIT_AS 256 Mo, RLIMIT_FSIZE 1 Mo. Avant toute ouverture à de vrais apprenants : conteneur sans réseau.
