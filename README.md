# PFA 08 : Tuteur pédagogique intelligent

**Apprendre Python, une compétence après l'autre.** Un tuteur qui estime ce que l'apprenant maîtrise, lui choisit
l'exercice suivant en expliquant pourquoi, et l'aide en citant le tutoriel officiel de Python.

**EMSI Moulay Youssef · Projet de fin d'année 2026–2027**

Réalisé par : BAID Yahya et BOUKA Wenn 


encadrant : Pr. Mohammed MESTARI

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/Interface-React%20%2B%20TypeScript-61DAFB?logo=react&logoColor=black)
![Mobile](https://img.shields.io/badge/Mobile-Expo%20Go-000020?logo=expo&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/Stockage-PostgreSQL-4169E1?logo=postgresql&logoColor=white)
[![Ouvrir dans Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/wennbm06-afk/YahyaBaid-wennBouka_pfa-08-26/blob/main/notebooks/PFA08_tester_les_scripts.ipynb)

> **Ce qui est démontré, et ce qui ne l'est pas.** Les modèles de suivi sont évalués sur des traces publiques
> d'élèves en mathématiques (ASSISTments 2009-2010), faute de traces Python. Les résultats mesurent donc une
> qualité de **prédiction** ; ils ne prouvent aucun gain d'apprentissage en Python. Les pourcentages affichés à
> l'apprenant sont des **estimations BKT**, pas une mesure de sa maîtrise. Chaque rapport sépare ce qui est
> recalculable, ce qui demande un rejeu et ce qui reste une hypothèse.

**Soutenance** · [Rapport final (PDF)](Soutenance/Rapport_PFA08_latex.pdf) · [source LaTeX](Soutenance/rapport_latex/rapport.tex) ·
[Présentation (PDF)](Soutenance/Presentation_PFA08.pdf) · [Vidéo de démonstration](Soutenance/Demo_PFA08.mp4) ·
[Rapport d'avancement n° 7](docs/rapport_avancement_7.md) · tous les livrables dans [`Soutenance/`](Soutenance/)

**Sommaire** · [Aperçu](#1-aperçu-en-images) · [Comment ça marche](#2-comment-ça-marche) ·
[Le parcours de l'apprenant](#3-le-parcours-de-lapprenant) · [Comment le tuteur choisit](#4-comment-le-tuteur-choisit-lexercice-suivant) ·
[Architecture](#5-architecture) · [Le domaine](#6-le-domaine--20-compétences-python) ·
[Résultats](#7-résultats-de-recherche) · [Bilan](#8-bilan-du-projet) · [Démarrer](#9-démarrer-en-5-minutes) ·
[Démonstrateur](#10-lancer-le-démonstrateur) · [Reproduire](#11-reproduire-tous-les-résultats) ·
[Organisation](#12-organisation-du-dépôt) · [Documents](#13-documents-de-référence)

---

## 1. Aperçu en images

Captures de l'interface du 22/12/2026, prises avec un compte de démonstration (`lina-demo`) qui a réussi
deux exercices de C01.

| | |
| :---: | :---: |
| ![Accueil](docs/captures/2026-12-22/01_accueil.png) | ![Mini-cours](docs/captures/2026-12-22/02_mini_cours.png) |
| **Accueil** : un compte par personne, pseudonyme unique | **Mini-cours** avant l'exercice, cité mot pour mot du tutoriel officiel |
| ![Exercice](docs/captures/2026-12-22/03_exercice.png) | ![Assistant](docs/captures/2026-12-22/04_assistant.png) |
| **Exercice** : énoncé, éditeur, « Pourquoi cet exercice ? » expliqué en mots | **Assistant** : réponse tirée du tutoriel, avec sa source, sans donner la solution |
| ![Carte](docs/captures/2026-12-22/05_carte_incomplete.png) | ![Mode sombre](docs/captures/2026-12-22/06_mode_sombre.png) |
| **Carte des compétences** : objectif choisi (C02), C01 laissée « incomplète » (2/3) | **Mode sombre**, au choix de l'apprenant |

## 2. Comment ça marche

Le tuteur repose sur trois briques, construites et évaluées séparément, puis réunies dans un démonstrateur web.

```mermaid
flowchart LR
    A["✍️ Réponse<br/>de l'apprenant"] --> B["🧪 Correction<br/>exécution isolée + tests"]
    B --> C["📈 Suivi des connaissances<br/>estimation BKT par compétence"]
    C --> D["🧭 Recommandation<br/>politique P2 + parcours"]
    D --> E["📄 Exercice suivant<br/>+ « Pourquoi cet exercice ? »"]
    E --> A
    C -.-> F[("PostgreSQL<br/>historique versionné")]
    D -.-> F
    G["💬 Assistant RAG<br/>tutoriel officiel de Python"] -.-> A
```

| Brique | Question à laquelle elle répond | Modèles | Comment on l'évalue |
| --- | --- | --- | --- |
| Suivi des connaissances | « Quelle est la probabilité que l'élève maîtrise cette compétence ? » | K0a, K0b (références), BKT, DKT | Prédire la réponse suivante d'élèves jamais vus (AUC, log-loss, calibration) |
| Recommandation | « Quel exercice lui donner maintenant ? » | P0 (hasard), P1, P2 | Scénarios écrits avant le code + apprenant simulé indépendant de BKT |
| Assistant RAG | « Comment fait-on… ? » | Recherche dans le tutoriel (mots + sens), réponse extractive citée | Jeu de questions figé avant le code : section trouvée, abstention hors corpus, garde-fou |

Ce qui se passe quand l'apprenant clique sur « Soumettre » :

```mermaid
sequenceDiagram
    autonumber
    actor L as Apprenant
    participant UI as Interface (React)
    participant API as API (FastAPI)
    participant BAS as Bac à sable
    participant T as Tuteur (BKT + P2)
    participant DB as Stockage

    L->>UI: écrit son code, « Soumettre »
    UI->>API: POST /interactions (requete_id)
    API->>BAS: exécute le code + les tests (processus isolé, 5 s, 256 Mo)
    BAS-->>API: verdict : réussi, échec, erreur, temps dépassé ou incident
    alt verdict sur l'apprenant
        API->>T: mise à jour de l'estimation BKT
        T->>DB: interaction + état versionné
    else incident technique
        API->>DB: incident enregistré, estimation inchangée
    end
    API-->>UI: résultat + estimation mise à jour
    L->>UI: « Exercice suivant »
    UI->>API: POST /recommandations (emission_id)
    API->>T: compétence en cours ? sinon politique P2
    T-->>UI: exercice + justification
```

## 3. Le parcours de l'apprenant

```mermaid
flowchart TD
    S([Connexion]) --> R{"Le tuteur choisit<br/>ou objectif sur la carte ?"}
    R -- tuteur --> P["Exercice de la compétence en cours<br/>tant que ses 3 exercices ne sont pas réussis"]
    R -- objectif --> O["Exercice de la compétence choisie<br/>+ prérequis proposés, non imposés"]
    P --> MC["Mini-cours animé<br/>(tutoriel officiel)"]
    O --> MC
    MC --> X["Exercice : écrire le code"]
    X --> SUB{"Soumettre"}
    SUB -- réussi --> N["Estimation BKT mise à jour<br/>« Exercice suivant »"]
    SUB -- pas encore --> X
    X -- bloqué --> C["Voir la correction<br/>l'exercice n'est plus compté"]
    C --> V["Variante à réussir<br/>même question, autres noms et valeurs"]
    V --> SUB
    N --> R
    X -. question .-> AS["Assistant : extrait du tutoriel<br/>cité, ou abstention"]
```

- **Un compte par personne.** Pseudonyme unique (à la casse près), mot de passe haché (scrypt), session de 12 h ;
  les données d'un compte ne sont lisibles qu'avec sa session.
- **Mini-cours avant chaque exercice.** Quelques étapes animées, citées mot pour mot du tutoriel officiel de
  Python (13 compétences sur 15 ; C19 et C20 n'y figurent pas). On peut le passer.
- **Correction sans tricherie.** « Voir la correction » montre la solution, mais l'exercice n'est plus compté :
  l'apprenant valide la notion sur une **variante** (3 par exercice, 135 en tout). Recopier la correction d'origine
  ne passe pas les tests d'une variante, ce que vérifient les tests automatiques.
- **Finir ce qu'on a commencé.** Quand le tuteur choisit, il fait réussir les trois exercices de la compétence
  commencée avant d'en ouvrir une autre (une variante réussie compte pour son exercice). Choisir un objectif sur la
  carte permet d'en sortir ; la compétence quittée y reste marquée « incomplète », avec son compteur.
- **Assistant épinglable**, sur tous les écrans (Alt + A), et **mode sombre**.

## 4. Comment le tuteur choisit l'exercice suivant

**1. Estimer.** Après chaque réponse, BKT met à jour la probabilité que l'apprenant maîtrise la compétence
(équations et exemples calculés à la main : `docs/note_bkt.md`). Le tuteur déclare une compétence maîtrisée
quand l'estimation atteint **0,95**.

**2. Finir la compétence en cours** (démonstrateur, PARCOURS-1). Si la compétence de la dernière réponse a encore
des exercices non réussis, le choix se fait parmi eux.

**3. Sinon, la politique P2 choisit la compétence** au score le plus élevé, parmi celles qui ne sont pas encore
maîtrisées et dont les prérequis bloquants le sont :

```
score(c) = besoin(c) × préparation(c) × diversité(c)

besoin(c)      = 1 − m(c)                          ce qu'il reste à apprendre
préparation(c) = Π  m(s) ^ poids(type de l'arc)    les prérequis s sont-ils acquis ?
diversité(c)   = f si les k dernières tentatives sur c sont des échecs, 1 sinon
```

puis l'exercice dont la difficulté est la plus proche de celle visée pour ce niveau. Les poids, paliers et
seuils sont dans `backend/configs/recommandation.yaml`. L'interface traduit ce calcul en mots (« Pourquoi cet
exercice ? ») et garde le détail chiffré replié.

```mermaid
flowchart LR
    H["Historique<br/>de l'apprenant"] --> Q{"Compétence en cours<br/>pas finie ?"}
    Q -- oui --> E1["Un de ses exercices<br/>non réussis"]
    Q -- non --> K["Compétences candidates<br/>non maîtrisées, prérequis acquis"]
    K --> S["Score P2<br/>besoin × préparation × diversité"]
    S --> E2["Exercice à la difficulté visée"]
    E1 --> J["Exercice + justification"]
    E2 --> J
```

> **Noms des politiques.** Depuis S6, les politiques s'appellent **P0, P1, P2** ; le protocole, les scénarios et les
> sorties de S5 (`reports/s5/`) les nomment R0, R1, R2 (P0 = R0, P1 = R1, P2 = R2), pour éviter la confusion avec
> les recommandations R1 à R13 de l'encadrant. L'API et le code refusent les anciens noms.

## 5. Architecture

```mermaid
flowchart TB
    subgraph NAV["Navigateur"]
        UI["Interface apprenant<br/>React + Vite + TypeScript<br/>pages · composants · textes · thème"]
    end
    subgraph TEL["Téléphone (Expo Go)"]
        MOB["Application mobile<br/>React Native + expo-router<br/>onglets · textes et règles du web partagés"]
    end
    subgraph BACK["backend/ (Python)"]
        API["api/<br/>routes FastAPI, contrats, accès"]
        TUT["tuteur/<br/>service, banque, variantes,<br/>objectif, parcours"]
        KT["knowledge_tracing/<br/>BKT, DKT"]
        REC["recommendation/<br/>politiques P0 · P1 · P2"]
        RAG["tutoring/<br/>corpus, recherche, réponse,<br/>garde-fous, mini-cours"]
        CMP["comptes/ · corrections/"]
        SBX["domain_model/<br/>graphe, bac à sable"]
    end
    DB[("PostgreSQL<br/>13 tables")]
    UI -- "HTTP / JSON uniquement" --> API
    MOB -- "HTTP / JSON (Wi-Fi local)" --> API
    API --> TUT
    API --> RAG
    API --> CMP
    TUT --> KT
    TUT --> REC
    TUT --> SBX
    TUT --> DB
    CMP --> DB
```

- **Le web et le mobile ne parlent au backend que par l'API**, la même pour les deux. Le mobile reprend les textes,
  les règles et les appels de `frontend/src` sans les recopier (Metro ne remplace que `config.ts` et `api/client.ts`).
- **Le frontend ne parle au backend que par l'API.** Il ne reçoit jamais les tests ni les solutions des exercices,
  sauf par `POST /corrections` (bouton « Voir la correction », écart à la règle sans validation de l'encadrant consignée).
- **Le code de l'apprenant est exécuté à part** : processus séparé, limites de temps (5 s) et de mémoire (256 Mo).
  C'est suffisant pour un prototype ; un moteur « conteneur » (Docker jetable, sans réseau) est prêt mais pas activé.
- **Stockage** en mémoire par défaut, ou PostgreSQL (`PFA08_DSN`) : 10 tables dans `backend/sql/schema.sql` et 3
  ajoutées par migration (comptes, sessions, corrections vues). Chaque état est versionné et les recommandations
  sont idempotentes.
- **Toutes les constantes sont dans `backend/configs/`** (et `frontend/src/reglages.ts`) ; aucune valeur n'est codée
  en dur dans la logique.

## 6. Le domaine : 20 compétences Python

Le référentiel compte **20 compétences** (`C01` variables … `C20` tests), dont un **noyau de 15** utilisé par le
démonstrateur, reliées par **32 prérequis typés** : obligatoire, recommandée, approfondissement. Seul un arc
obligatoire **validé par l'encadrant** peut bloquer un exercice ; aucune validation n'est consignée dans le dépôt,
donc aucun arc ne bloque d'exercice.

![Graphe de prérequis](reports/figures/graphe_prerequis.png)

La banque du démonstrateur contient **45 exercices** (3 par compétence du noyau) et **135 variantes** (3 par
exercice) ; la grille de relecture de l'encadrant (`docs/grille_relecture_exercices_v1.csv`) n'a pas de décision
remplie.

## 7. Résultats de recherche

**Suivi des connaissances : prédire la réponse suivante** d'élèves jamais vus (ASSISTments, partie test) :

```mermaid
xychart-beta
    title "AUC sur la partie test (plus haut = meilleure prédiction)"
    x-axis ["K0a", "K0b", "BKT", "DKT"]
    y-axis "AUC" 0.5 --> 0.8
    bar [0.622, 0.713, 0.717, 0.755]
```

DKT gagne **+0,042** sur K0b [IC 95 % +0,037 ; +0,047], stable sur 5 graines (+0,0430 ± 0,0010), et se rejoue à
l'identique dans un environnement neuf.

**Recommandation : un résultat négatif assumé.** P2 respecte 10 scénarios sur 10 (P1 : 8, P0 : 1). Mais face à un
apprenant simulé indépendant de BKT, **aucune politique ne mène à la maîtrise** : BKT surestime la maîtrise
(« fausses maîtrises », à droite).

![Simulation S5](reports/figures/simulation_s5.png)

Les correctifs de S6, évalués une seule fois selon un protocole scellé à l'avance, sont jugés : (a) preuve sur un
exercice difficile **inefficace** ; (b) a priori prudents **partiel** (fausses maîtrises −28 %, 50 % visés). Le
démonstrateur reste donc sur la configuration de S5 (K_ref).

**Une autre règle de maîtrise : verdict « nuisible ».** Le protocole S7, scellé le 16/12, comparait à la décision
BKT (seuil 0,95) une règle sans estimation : n réussites à difficulté ≥ d, espacées d'au moins e tentatives. La
campagne a été exécutée une seule fois, le 18/12 (révision `58c24bf`). Pour la règle principale D_E(3, 2, 5), les
fausses maîtrises augmentent : ΔFM +0,67 [IC 98,33 % : +0,42 ; +0,93] ; la grille de 18 réglages n'est pas
« stable » (12 points sur 18, 15 exigés). Le démonstrateur reste sur K_ref (`reports/s7/`).

**Assistant RAG.** Évalué sur un jeu de questions figé avant le code, partie test exécutée une seule fois :
temps 1 (recherche par mots), succès 14/23, abstention correcte 7/7, garde-fou 3/3 ; recherche par le sens
(RAG-9, jeu v3), section trouvée 16/27 (contre 10/27 avant), mais abstention lointaine 1/2 (contre 2/2).
Le binôme a gardé la recherche par le sens (RAG-9 bis, 24/12) ; l'abstention sur une question hors du tutoriel
reste une limite connue.

## 8. Bilan du projet

```mermaid
timeline
    title Jalons du PFA 08
    S2 : Données et architecture
    S3 : Références K0 et BKT
    S4 : DKT
    S5 : Recommandation et PostgreSQL
    S6 : Correctifs du suivi
    S7 : Démonstrateur web
    S8 : Intégrité, RAG, interface web et mobile
```

| Semaine | Jalon | Résultat principal | Preuves dans le dépôt |
| --- | --- | --- | --- |
| S2 | Données et architecture | ASSISTments audité : 525 534 → 312 232 interactions après nettoyage (92 373 lignes retirées par les deux filtres antérieurs, compétence manquante et `original` ≠ 1, puis 120 929 au dédoublonnage ; le brut compte 123 778 doublons au sens (commande, compétence)) ; partition 70/15/15 **par apprenant** (2 914 / 624 / 625) | `reports/audit/`, `data/splits/`, `reports/graph/` |
| S3 | Références K0 et BKT | AUC test : K0a 0,622 · K0b 0,713 · BKT 0,717 | `reports/resultats_s3.json`, `docs/note_bkt.md` |
| S4 | DKT | AUC test 0,755, soit +0,042 sur K0b [IC 95 % +0,037 ; +0,047] ; stable sur 5 graines (+0,0430 ± 0,0010) ; rejeu à l'identique dans un environnement neuf | `reports/resultats_s4.json`, `reports/dkt/`, `reports/rejeu/` |
| S5 | Recommandation | P2 respecte 10 scénarios sur 10, P1 8, P0 1 (R2, R1, R0 dans le rapport n° 5) ; **mais face à un apprenant simulé, aucune politique ne mène à la maîtrise** (BKT surestime la maîtrise) ; PostgreSQL branché | `reports/s5/`, `docs/protocole_s5.md` |
| S6 | Correctifs du suivi | Protocole scellé avant les correctifs ; évaluation unique : (a) preuve sur un exercice difficile **inefficace** (redondante avec les paliers de difficulté de P1 et P2, diagnostic post hoc) ; (b) a priori prudents (L0, T et G modifiés, plus large que la « transition plus faible » annoncée au rapport n° 5) **partiel** : fausses maîtrises −28 % (50 % visés), compétences maîtrisées +0,07 sur 15 ; l'apprenant simulé ne maîtrise toujours presque rien (0,82 sur 15 ; oracle 15) | `reports/s6/`, `docs/protocole_s6.md` |
| S7 | Démonstrateur | Python passé sous `backend/`, API découpée (routes / service métier), interface apprenant React + TypeScript, banque v1 (39 exercices, 3 par compétence du noyau, **non relue par l'encadrant**), mode objectif ; expertise S7 : validation partielle, sous condition de clore E1 à E4 | `backend/`, `frontend/`, `docs/captures/` |
| S8 | Intégrité, RAG, interface web et mobile | E3 et E4 clos ; E1 et E2 restés ouverts (rejeu de niveau 2 et PV non signé). Corrections : limites affichées (B1), incidents sans mise à jour BKT (B2), états versionnés et recommandations idempotentes (B3), correctif (a) en garde-fou configurable (B4) ; bac à sable conteneur prêt, non activé (E8). Campagne unique du protocole S7 (C1, 18/12) : règle de maîtrise espacée **nuisible** (fausses maîtrises +0,67), démonstrateur inchangé. RAG-0 à RAG-9 bis (blocage levé par le binôme le 20/12 ; recherche par le sens gardée). Interface : comptes, Profil, assistant épinglable, mini-cours, correction et variantes, raison en mots, mode sombre, parcours par compétence ; application mobile Expo Go, MOBILE-0 à MOBILE-4, thème et assistant épinglable sur téléphone (fonctions demandées par le binôme, **sans validation de l'encadrant consignée** ; essai sur téléphone consigné : connexion et accueil) | `docs/suivi_s8.md`, `docs/journal_decisions.md`, `reports/s7/`, `reports/rag/` |

Le résultat négatif de S5 est assumé : le protocole était scellé avant l'expérience, et les correctifs ont été
évalués en S6 sur des scénarios nouveaux. Le résultat de S6 l'est aussi : la surestimation par BKT n'explique pas à
elle seule l'échec en simulation. Le démonstrateur reste sur la configuration de S5, aucun correctif n'ayant obtenu
le verdict « efficace » fixé à l'avance.

**Ce qui n'a pas été fait dans le cadre du PFA.** Ces points restent ouverts ; le dépôt ne contient aucun résultat
à leur sujet, et aucun chiffre ne doit leur être attribué.

- **E1 et E2** : rejeu de niveau 2 tenté le 20/12 puis abandonné sur ce poste (installation jamais terminée,
  disque plein), aucun résultat ; procès-verbal du rejeu (`docs/pv_rejeu.md`) non signé.
- **Traces d'apprenants en Python (R11)** : aucune ; les modèles restent évalués sur ASSISTments (mathématiques),
  et aucun gain d'apprentissage n'est démontré.
- **Validations de l'encadrant** : arcs obligatoires du graphe, banque d'exercices et variantes, route
  `POST /corrections`, reprise du tutoriel Python : aucune n'est consignée.
- **Bac à sable conteneur (E8)** : écrit, non activé ; le démonstrateur exécute le code avec une isolation par
  processus.
- **Application mobile** : seuls la connexion et l'accueil ont un essai consigné sur un téléphone ; l'API y est
  jointe en HTTP sur le Wi-Fi local (mot de passe et jeton en clair).

## 9. Démarrer en 5 minutes

Sans télécharger de données :

```bash
git clone https://github.com/wennbm06-afk/YahyaBaid-wennBouka_pfa-08-26
cd YahyaBaid-wennBouka_pfa-08-26
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r backend/requirements.txt
cd backend
python -m pytest -q                # suite complète ; les tests PostgreSQL sont ignorés sans serveur
python scripts/run_recommandation.py   # P0, P1, P2 sur les 10 scénarios (étiquetés R0-R2, comme en S5)
```

> **Tester tous les scripts en un clic.** Le notebook [`notebooks/PFA08_tester_les_scripts.ipynb`](notebooks/PFA08_tester_les_scripts.ipynb)
> installe le projet, télécharge le corpus, exécute les scripts de S2 à S5 et compare chaque résultat aux valeurs
> des rapports. Dans Colab : *Exécution → Tout exécuter*. Mode `rapide` ≈ 15 à 20 min (36 contrôles) ;
> mode `complet` réentraîne aussi DKT (plusieurs heures).

Les tests se lancent depuis `backend/` (où se trouve `pytest.ini`). Python 3.11 ou plus récent. Ils couvrent le
graphe, le nettoyage, la partition, BKT (exemples calculés à la main), DKT (causalité au niveau de la commande), la
recommandation, le parcours, l'exécution isolée (verdicts, incidents), l'API (états versionnés, émissions
idempotentes, comptes, aucune fuite de tests ni de solutions hors `POST /corrections`), les variantes et le RAG.
Sur un poste très chargé, l'interpréteur peut ne pas démarrer à temps : la soumission est alors un « incident
technique », que les tests rejouent avec la même requête (`backend/tests/rejeu_incident.py`).

## 10. Lancer le démonstrateur

Prérequis : Python 3.11 ou plus récent, Node.js 20.19 ou 22.12 et plus (exigence de Vite 8). Aucune donnée à
télécharger : le démonstrateur n'utilise que le référentiel, la banque et ses variantes
(`backend/domain_model/exercises/`).

**Terminal 1 : l'API** (depuis la racine du dépôt, environnement de la §9 activé)

```bash
pip install -r backend/requirements.txt                      # une fois
PYTHONPATH=backend/src python backend/scripts/telecharger_modele_sens.py   # une fois : modèle de l'assistant (470 Mo)
uvicorn --app-dir backend/src pfa08.api.app:app              # API sur http://127.0.0.1:8000 (stockage en mémoire)
PFA08_DSN=postgresql://user@localhost/pfa08 uvicorn --app-dir backend/src pfa08.api.app:app   # ou PostgreSQL
```

**Terminal 2 : l'interface**

```bash
cd frontend
npm install                                                  # une fois
npm run dev                                                  # interface sur http://localhost:5173
```

**Ou en une commande** (Git Bash sous Windows, ou Linux) : `bash backend/scripts/demarrer_demo.sh` lance l'API et
l'interface (et un cluster PostgreSQL local si `PFA08_PG_DATA` est donné) ; Ctrl+C arrête ce qu'il a lancé. La chaîne
de connexion vient de `PFA08_DSN` ou d'un fichier hors du dépôt (`~/.pfa08/dsn`) : aucun mot de passe dans le dépôt.
Variables et détails en tête du script.

**Visite guidée**, à l'adresse http://localhost:5173 :

1. **Vitrine** (`/`), puis **Créer un compte** : « Créer un compte » (pseudonyme unique de 3 à 32 caractères : lettres sans accent, chiffres, `-`,
   `_` ; ni nom ni courriel ; mot de passe d'au moins 8 caractères), ou « Se connecter ».
2. **Mini-cours**, puis **exercice** : pour un nouvel apprenant, `EX-C01-01` (variables), avec « Pourquoi cet
   exercice ? » en mots (le calcul P2 reste dépliable).
3. **Soumettre** : le backend exécute le code dans son bac à sable et répond « Réussi ! » ou « Pas encore », avec
   l'estimation BKT mise à jour.
4. **Exercice suivant** : le tuteur reste sur la compétence tant que ses trois exercices ne sont pas réussis.
   Bloqué ? « Voir la correction », puis une variante à réussir.
5. **Progression** : carte des compétences (anneau = estimation, compteur = exercices réussis), barre par compétence
   (le trait marque le seuil de 95 %), justification de la recommandation en cours.
6. **Objectif** (facultatif) : sur la carte, toucher une compétence puis « Travailler cette compétence » ; le tuteur
   propose, sans l'imposer, jusqu'à 3 prérequis à consolider. « Laisser le tuteur choisir » rend la main.
7. **Profil** : compte, sessions ouvertes, objectif, mot de passe, « Se déconnecter partout ».
8. **Assistant** (bouton en bas à droite, ou Alt + A) : réponse tirée du tutoriel avec son exemple et sa source ;
   « Épingler » le garde ouvert à côté du travail.
9. **Thème** : bouton ☾ / ☀ de l'en-tête ; sans choix, le thème suit celui du système.

Tests de l'interface : `npm run tester` (Vitest) et `npm run verifier` (types), dans `frontend/`. Détails de
l'interface : `frontend/README.md`. Parcours testés de bout en bout : `docs/test_parcours_apprenant.md`.
**Sur téléphone (Expo Go)** : les mêmes écrans en onglets (Accueil, Exercice, Progression, Profil), l'assistant
ouvert par-dessus ou épinglé en bas de l'écran, le bouton ☾ / ☀ dans la barre de titre. L'éditeur n'a pas de coloration syntaxique, mais une
rangée de touches rapides (`⇥`, `:`, parenthèses, guillemets…) et l'indentation reprise après un retour à la ligne.

```bash
PFA08_HOTE_API=0.0.0.0 bash backend/scripts/demarrer_demo.sh   # API ouverte sur le Wi-Fi local
cd mobile && npm install && npm start                          # QR code à scanner avec Expo Go
```

L'adresse de l'API vue du téléphone va dans `mobile/.env.local` (non versionné ; modèle : `.env.example`).
**Limite** : en HTTP, le mot de passe et le jeton circulent en clair sur le Wi-Fi ; à réserver à un réseau de
confiance. Détails : `mobile/README.md` ; plan : `docs/plan_mobile.md`. Tests du mobile : `npm run tester` et
`npx tsc --noEmit`, dans `mobile/`.

| Route | Rôle |
| --- | --- |
| `POST /interactions` | Soumettre le code d'un exercice : correction avec isolation par processus, mise à jour de l'estimation (`requete_id` pour l'idempotence) |
| `GET /etat/{apprenant}` | Estimation par compétence, historique, compétences déclarées maîtrisées, avancement (exercices réussis sur le total) |
| `GET /historique/{apprenant}` | Dernières réponses, la plus récente d'abord : code envoyé par l'apprenant, verdict, date, correction vue, incidents marqués non comptés (page Profil) ; jamais les tests ni la solution |
| `POST /recommandations` (`apprenant_id`, `politique`, `objectif`, `emission_id`) | Exercice suivant et sa justification, enregistrés une seule fois par `emission_id` (autre demande sous le même identifiant : 409) |
| `GET /recommandations/{apprenant}?politique=P2` | **Dépréciée** : même résultat, enregistré à chaque appel ; gardée pour compatibilité |
| `GET /recommandations/{apprenant}?objectif=C05` | Exercice de la compétence choisie, prérequis proposés (non imposés), statut `objectif_atteint` une fois maîtrisée |
| `GET /recommandations/{apprenant}/apercu` | Même calcul, sans enregistrer (écran de progression) |
| `GET /competences` | Référentiel (noms, noyau, prérequis), seuil de maîtrise et L0 |
| `GET /exercices?competence=C05`, `GET /exercices/{id}` | Énoncé et difficulté, **jamais** les tests ni la solution (variantes comprises) |
| `POST /aide` | Aide citée tirée du tutoriel officiel de Python, ou abstention ; ne change pas la progression |
| `GET /cours/C05` | Mini-cours de la compétence, cité mot pour mot du tutoriel (vide pour C19 et C20) |
| `POST /corrections`, `GET /corrections/{id}` | Correction d'un exercice et exercices déjà corrigés ; l'exercice n'est plus compté, un exercice similaire est proposé (variante d'abord). Seule route qui renvoie une solution (écart sans validation de l'encadrant consignée) |
| `POST /essais` | Exécute un code dans le bac à sable sans rien enregistrer |
| `POST /comptes`, `POST /sessions` | Inscription (pseudonyme unique) et connexion ; renvoient un jeton de session |
| `POST /sessions/deconnexion`, `GET /moi`, `POST /moi/mot-de-passe`, `POST /moi/deconnexion-partout` | Déconnexion, profil, mot de passe, fermeture de toutes les sessions |
| `GET /moi/sessions`, `POST /moi/sessions/{id}/fermer`, `POST /moi/deconnexion-autres` | Appareils connectés (appareil, dernière activité, session courante marquée ; jamais le jeton), fermeture d'une session, des autres |

Les données d'un compte ne sont accessibles qu'avec sa session (`Authorization: Bearer <jeton>`) : 401 sans
session, 403 avec celle d'un autre compte. Seule l'empreinte du jeton est conservée. Un identifiant sans compte
garde le comportement de S5 (scripts, tests). L'API n'accepte les appels d'un navigateur que depuis l'interface
(CORS, `backend/configs/demonstrateur.yaml`).

| Problème | Cause probable |
| --- | --- |
| « API injoignable à http://127.0.0.1:8000 » | Le terminal 1 n'est pas lancé, ou l'API écoute sur un autre port (`VITE_URL_API` dans `frontend/.env.development`) |
| Erreur CORS dans la console du navigateur | L'interface tourne sur une autre adresse que `localhost:5173` : l'ajouter à `cors.origines_autorisees` de `backend/configs/demonstrateur.yaml` |
| `Port 5173 is already in use` | Une autre instance de Vite tourne ; le port est fixe, car c'est lui qu'autorise le CORS |
| « Incident technique » à la soumission | Machine très chargée : l'interpréteur n'a pas démarré dans la marge technique (`bac_a_sable.marge_technique_s`) ; l'estimation n'est pas touchée, il suffit de renvoyer |

Sans PostgreSQL, les données disparaissent à l'arrêt de l'API.

## 11. Reproduire tous les résultats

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

| Étape | Commande (depuis la racine) | Sortie |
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
| Persistance | `bash backend/scripts/pg_local.sh` (PostgreSQL temporaire ; Linux ou Windows avec Git Bash) | tests de bout en bout PostgreSQL |
| S6 · évaluation des correctifs | `python -u backend/scripts/evaluer_s6.py --processus 2` (≈ 50 min ; `--essai` : contrôle hors protocole) | `reports/s6/` |
| S6 · diagnostic (post hoc) | `python backend/scripts/diagnostic_s6_post_hoc.py` | `reports/s6/diagnostic_post_hoc.json` |
| RAG · évaluation | `python backend/scripts/evaluer_rag.py` | `reports/rag/` |

## 12. Organisation du dépôt

```
backend/                tout le Python
  configs/              toutes les constantes : graines, bornes, seuils, recommandation, démonstrateur (API, CORS,
                        bac à sable, parcours), RAG, comptes
  domain_model/         référentiel (competences.yaml), graphe (prerequis.yaml), scénarios de contrôle,
                        exercises/ (45 exercices, 135 variantes, banque de contrôle synthétique)
  corpus/               tutoriel officiel de Python en français (source de l'assistant et des mini-cours)
  cours/                mini-cours (étapes citées du tutoriel)
  src/pfa08/
    data/               audit, nettoyage, partition d'ASSISTments
    domain_model/       graphe de prérequis, exécution isolée (processus ; conteneur prêt, non activé)
    knowledge_tracing/  K0a, K0b, BKT, DKT, mise à jour pas à pas, règle de maîtrise
    recommendation/     politiques P0-P2, scénarios S5 et S6, apprenant simulé
    evaluation/         métriques, bootstrap apparié par apprenant, décision et diagnostic S6
    tuteur/             service du démonstrateur : correction → BKT → recommandation ; banque, variantes,
                        objectif, parcours, émissions idempotentes, incidents
    tutoring/           assistant RAG (corpus, recherche par mots et par le sens, réponse, garde-fous), mini-cours
    comptes/            comptes, mots de passe (scrypt), sessions
    corrections/        corrections vues et exercice similaire
    api/                couche web seule : app.py, routes/ (un fichier par groupe), contrats, accès, persistance
  scripts/              un script par expérience (voir §11) ; rejeu.sh enchaîne S2 → S5
  tests/                tests unitaires, d'API et PostgreSQL
  sql/                  schema.sql (10 tables) et migrations (3 tables de plus)
frontend/               interface apprenant (React + Vite + TypeScript) ; parle au backend uniquement par l'API
  src/pages/            accueil, exercice, progression, profil
  src/components/       éditeur (Monaco), carte, justification, mini-cours, correction, assistant, thème…
  src/textes/           tous les textes affichés ; src/reglages.ts : les réglages (src/config.ts : adresse de l'API)
mobile/                application mobile (Expo Go) : même API, code partagé avec frontend/src ; voir mobile/README.md
  app/                  écrans (expo-router) : connexion, (onglets)/ accueil, exercice, progression, profil ; assistant
  src/composants/       éditeur à touches rapides, carte SVG, exercice/, profil/, thème…
  src/session/          session et objectif gardés dans le trousseau chiffré du téléphone
reports/                toutes les sorties chiffrées et les figures citées dans les rapports
Soutenance/             rapport final, présentation, vidéo de démonstration et texte à dire, captures, logo ;
  outils/               scripts qui produisent ces fichiers (voir Soutenance/README.md)
docs/                   voir §13 ; docs/captures/ : captures d'écran datées
data/splits/            manifestes de partition (versionnés) ; data/raw/ et data/processed/ ne le sont pas
notebooks/              notebook Colab de rejeu
```

> **Chemins avant le 11/12/2026.** Jusqu'au commit `4ce845b`, le Python était à la racine (`src/`, `scripts/`,
> `tests/`, `configs/`, `domain_model/`, `sql/`). Les rapports n° 1 à 6, les protocoles scellés et les anciennes
> entrées du journal citent ces chemins, valables à leurs commits ; la table de correspondance est dans
> `docs/journal_decisions.md`.

## 13. Documents de référence

| Fichier | Contenu |
| --- | --- |
| `Soutenance/` | Livrables de fin de projet : rapport final (LaTeX et PDF, avec diagrammes UML), présentation de 19 diapositives (PDF, PowerPoint, vidéo intégrée), vidéo de démonstration muette et légendée (MP4) et son texte à dire, captures du web et du mobile |
| `docs/rapport_avancement_6.md`, `docs/rapport_avancement_7.md` | Rapports d'avancement n° 6 et 7 |
| `docs/note_bkt.md` | Équations de BKT (convention avant / après réponse) et deux séquences calculées à la main |
| `docs/architecture.md` | Modules, flux d'une interaction, schéma de données, contrats d'API |
| `docs/protocole_s5.md`, `docs/protocole_s6.md`, `docs/protocole_s7.md` | Protocoles scellés avant les expériences |
| `docs/plan_rag.md`, `docs/evaluation_rag_*.md` | Plan du RAG et ses évaluations |
| `docs/plan_bac_a_sable_e8.md` | Renforcement du bac à sable (moteur conteneur) |
| `docs/rejeu.md`, `docs/pv_rejeu.md` | Rejouer la chaîne, valeurs attendues, procès-verbal |
| `docs/journal_decisions.md` | Chaque décision de méthode, datée, avec sa justification et sa preuve |
| `docs/suivi_s8.md` | Suivi des étapes de S8 et de ce qui est resté sans validation |
| `docs/grille_relecture_*.csv` | Grilles de relecture du graphe et des exercices, préparées pour l'encadrant (sans décision remplie) |

**Règles de méthode suivies.**

- **Partition par apprenant** : un élève est entièrement dans l'entraînement, la validation ou le test.
- **Causalité** : la prédiction de la réponse *t* n'utilise que les réponses précédentes ; des tests le vérifient.
- **Sélection sur la validation uniquement** ; le test d'ASSISTments, déjà consulté en S3 et S4, ne sert plus à
  aucune décision.
- **Incertitude** : intervalles de confiance par bootstrap sur les apprenants.
- **Critères avant le code** : scénarios, protocoles et jeux d'évaluation sont versionnés dans un commit antérieur
  à l'implémentation.

**Repères dans l'historique.**

| Commit | Contenu |
| --- | --- |
| `23fc211` | Contenu d'un autre projet déposé par erreur ; remplacé au commit suivant (conservé pour garder les identifiants cités dans les rapports) |
| `a8353b7` | État de clôture S4 |
| `5f95fa6` · `6656bf6` · `6bd41a3` | S5 : protocole scellé sans code ; recommandation et persistance ; état du rapport n° 5 |
| `59cc427` · `67c1812` · `01f0852` | S6 : protocole scellé sans code ; évaluation exécutée une fois ; résultats et diagnostic |
| `72648b2` | S7 : déplacement du Python sous `backend/` (aucun contenu modifié) |
| `8632cdd` · `ad8fef2` · `f7a5f95` · `d196394` | S8 : protocole S7 scellé ; incidents (B2) ; états versionnés (B3) ; correctif (a) testé (B4) |
| `3d8ed45` → `c48406f` | S8 : RAG-0 (plan) à RAG-9 (recherche par le sens) |
| `53a28fa` · `3cd74df` · `166802c` | S8 : comptes ; interface (Profil, assistant épinglable) ; mini-cours, correction, variantes, mode sombre |
| `4f2078b` | S8 : RAG-9 bis (recherche par le sens gardée) et plan de la version mobile |
| `371a580` → `b31fca7` | S8 : application mobile, MOBILE-1 à MOBILE-4, thème et assistant épinglable sur téléphone |
| `d1becea` · `61c0f8c` | Bilan final du README ; campagne S7 (verdict nuisible) rétablie dans le bilan |
| `406defc` · `048da5d` · `00ddf36` | Livrables de soutenance (`Soutenance/`) ; ajustement du rapport final ; rapport d'avancement n° 7 |

## Données

ASSISTments 2009-2010 Skill Builder, édition « originale » (Feng, Heffernan et Koedinger, 2009),
téléchargée depuis le dépôt public `CAHLR/pyBKT-examples`. Les identifiants d'élèves sont ceux,
pseudonymisés, du jeu public ; aucune donnée d'élève de l'EMSI n'est présente dans ce dépôt. Le corpus de
l'assistant est le tutoriel officiel de Python 3.15.3 en français, repris sans modification avec sa provenance et
sa licence (`backend/corpus/tutoriel_python_fr/`, sans approbation de l'encadrant consignée).
