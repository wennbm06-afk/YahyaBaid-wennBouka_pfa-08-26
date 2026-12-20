# Interface apprenant — PFA 08

Application web (React + Vite + TypeScript) qui permet à un élève de travailler avec le tuteur : il choisit un
pseudonyme, reçoit l'exercice recommandé, écrit son code Python, le soumet, puis consulte sa progression.

**Séparation stricte.** Ce dossier n'importe aucun fichier du backend : il ne parle au tuteur que par l'API HTTP
(`backend/`, FastAPI). Le code et les tests des exercices restent côté serveur ; l'interface n'en reçoit jamais
la solution.

## Lancer

Prérequis : Node.js 20.19 ou 22.12 et plus (exigence de Vite 8), et le backend lancé (depuis la racine du dépôt) :

```bash
uvicorn --app-dir backend/src pfa08.api.app:app --reload     # API sur http://127.0.0.1:8000
```

Puis, dans un autre terminal :

```bash
cd frontend
npm install          # une seule fois
npm run dev          # interface sur http://localhost:5173
```

| Commande | Rôle |
| --- | --- |
| `npm run dev` | Serveur de développement (port 5173, celui qu'autorise le CORS du backend) |
| `npm run verifier` | Vérification des types TypeScript |
| `npm run build` | Vérification des types puis construction dans `dist/` |
| `npm run apercu` | Sert la version construite |

## Configuration

| Réglage | Où | Valeur par défaut |
| --- | --- | --- |
| Adresse de l'API | `VITE_URL_API` dans `.env.development` (surcharge locale : `.env.development.local`, non versionné) | `http://127.0.0.1:8000` |
| Origines autorisées par l'API | `backend/configs/demonstrateur.yaml` (`cors.origines_autorisees`) | `http://localhost:5173`, `http://127.0.0.1:5173` |
| Format du pseudonyme, code initial de l'éditeur | `src/config.ts` | 3 à 32 caractères : lettres, chiffres, `-`, `_` |

## Organisation

```
src/
  api/          TOUS les appels HTTP au backend, et rien d'autre
    client.ts     requête JSON générique, erreurs ErreurApi
    tuteur.ts     une fonction par route de l'API
  types/api.ts  types des données échangées (miroir de backend/src/pfa08/api/contrats.py)
  pages/        un fichier par écran : Accueil, Exercice, Progression
  components/   EditeurCode (Monaco, thème « carnet »), CarteCompetences, CarteJustification, ResultatSoumission,
                BandeauObjectif, PrerequisProposes, BarreMaitrise, Difficulte, Logo, Etat
  carte/        disposition.ts : placement des compétences sur la carte (calcul pur, sans rendu)
  hooks/        useAppel : chargement, erreur et relance d'un appel
  session/      pseudonyme et objectif (validation, conservation dans le navigateur ; objectif rangé par pseudonyme)
  styles/       theme (variables), composants, accueil, exercice, justification, progression, carte, objectif
  config.ts     tous les réglages du frontend (dont la géométrie de la carte)
  format.ts     pourcentages et libellés en français
```

## Apparence

Direction « carnet de progression » : papier clair pointillé, cartes arrondies, une couleur par sens
(terracotta pour agir, sauge pour « maîtrisé », miel pour « en cours », lavande pour la note du tuteur).
Polices Fraunces (titres) et Nunito (texte), installées par npm (`@fontsource-variable`, licence OFL) et servies
par l'application : aucun appel à un service de polices. Les animations sont coupées si le système demande
de réduire les mouvements.

## Dépendances

`package.json` impose `dompurify` 3.5.1 (champ `overrides`) : monaco-editor 0.58 fige la version 3.4.17, visée
par deux avis de sécurité (GHSA-qm7q-q8h9-jg8q, GHSA-hrxw-jjj6-2g2j). Le correctif proposé par `npm audit fix`
ramenait Monaco à la 0.53. À retirer quand une version de Monaco embarquera un `dompurify` corrigé.

## Écrans

| Écran | Contenu | Appels à l'API |
| --- | --- | --- |
| Accueil (`/`) | Présentation, saisie du pseudonyme | aucun |
| Exercice (`/exercice`) | Bandeau d'objectif, défi (compétence, difficulté, énoncé), note du tuteur (formule P2 en facteurs), prérequis proposés si un objectif est choisi (détour possible), panneau d'aide (question, niveau, extraits cités du tutoriel officiel ou abstention ; sans effet sur la progression), éditeur, « Soumettre », résultat avec la maîtrise avant → après | `GET /recommandations/{id}[?objectif=]` (en détour : `/apercu`), `GET /exercices/{id}`, `GET /competences`, `GET /etat/{id}`, `POST /interactions`, `POST /aide` |
| Progression (`/progression`) | Chiffres clés, bandeau d'objectif, carte des 15 compétences du noyau reliées par leurs prérequis (anneau = maîtrise, fiche au clic avec « Travailler cette compétence », objectif et prérequis proposés marqués), prochain défi, détail par compétence | `GET /competences`, `GET /etat/{id}`, `GET /recommandations/{id}/apercu[?objectif=]` |

La carte place chaque compétence selon la longueur du plus long chemin de prérequis qui y mène : tous les
arcs vont vers la droite. Rien n'y est codé en dur : elle se construit à partir de `GET /competences`.

L'éditeur Monaco est inclus dans l'application (pas de CDN) : l'interface fonctionne sans accès à Internet.
Chaque soumission porte une clé d'idempotence (`requete_id`) : un envoi retenté n'est compté qu'une fois.

`POST /recommandations` enregistre la recommandation émise (PostgreSQL), une seule fois par `emission_id` : seul
l'écran d'exercice l'appelle, avec un identifiant par recommandation voulue, pour qu'un appel refait (double rendu
de React en développement, « Réessayer ») ne l'enregistre pas deux fois (S8, B3 ; `GET /recommandations/{id}`
jusqu'au 16/12/2026, désormais déprécié).
L'écran de progression appelle `GET /recommandations/{id}/apercu`, même calcul sans enregistrement : consulter sa
progression n'ajoute rien à l'historique des recommandations.

**Objectif (13/12/2026).** L'apprenant peut choisir la compétence à travailler (fiche de la carte). L'objectif est
gardé dans le navigateur, une clé par pseudonyme (`PREFIXE_STOCKAGE_OBJECTIF` de `config.ts`), et envoyé à l'API
(`?objectif=`). Le calcul (exercice de l'objectif, prérequis proposés) est fait par le backend : l'interface ne
parcourt pas le graphe elle-même. Un détour par un prérequis lit la recommandation par l'aperçu, pour ne pas
enregistrer deux fois celle de l'objectif. « Laisser le tuteur choisir » efface l'objectif.
