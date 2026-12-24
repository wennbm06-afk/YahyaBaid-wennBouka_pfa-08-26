# Interface apprenant — PFA 08

Application web (React + Vite + TypeScript) qui permet à un élève de travailler avec le tuteur : il crée son
compte (pseudonyme unique et mot de passe) ou se connecte, reçoit l'exercice recommandé, écrit son code Python,
le soumet, consulte sa progression et son profil, et peut à tout moment ouvrir l'assistant.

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
| `npm run tester` | Tests unitaires (Vitest : client HTTP et session, règle du pseudonyme, mise en forme des réponses de l'assistant). Sous Windows, lancer depuis un chemin en `C:\` majuscule : depuis `c:\` (terminal de VS Code), Vitest échoue avec « failed to find the runner » |
| `npm run build` | Vérification des types puis construction dans `dist/` |
| `npm run apercu` | Sert la version construite |

## Configuration

| Réglage | Où | Valeur par défaut |
| --- | --- | --- |
| Adresse de l'API | `VITE_URL_API` dans `.env.development` (surcharge locale : `.env.development.local`, non versionné) | `http://127.0.0.1:8000` |
| Origines autorisées par l'API | `backend/configs/demonstrateur.yaml` (`cors.origines_autorisees`) | `http://localhost:5173`, `http://127.0.0.1:5173` |
| Format du pseudonyme, code initial de l'éditeur | `src/reglages.ts` | 3 à 32 caractères : lettres, chiffres, `-`, `_` |

## Organisation

```
src/
  api/          TOUS les appels HTTP au backend, et rien d'autre
    client.ts     requête JSON générique, jeton de session joint, erreurs ErreurApi
    tuteur.ts     une fonction par route du tuteur
    comptes.ts    inscription, connexion, déconnexion, profil (UI-2, 22/12/2026)
  types/api.ts  types des données échangées (miroir de backend/src/pfa08/api/contrats.py)
  pages/        un fichier par écran : Vitrine, Accueil (connexion, inscription), AccueilApprenant, Exercice, Progression, Profil
  components/   EditeurCode (Monaco, thème « carnet »), CarteCompetences, CarteJustification, ResultatSoumission,
                BandeauObjectif, PrerequisProposes, BarreMaitrise, Difficulte, Logo, Etat, FormulaireCompte,
                ChampMotDePasse, MenuCompte, AssistantFlottant, PanneauAide, ReponseMiseEnForme
  aide/         miseEnForme.ts : découpage des réponses de l'assistant (sections, code, listes ; calcul pur)
  justification/ motivation.ts : « Pourquoi cet exercice ? » en mots, sans chiffre (calcul pur)
  cours/        animation.ts : ce qui est visible d'un mini-cours à chaque instant (calcul pur)
  theme/        theme.ts : thème clair ou sombre (choix gardé, préférence du système sinon)
  carte/        disposition.ts : placement des compétences sur la carte (calcul pur, sans rendu)
  hooks/        useAppel : chargement, erreur et relance d'un appel
  session/      session du compte (session.tsx), exercice ouvert (exerciceCourant.tsx), objectif rangé par
                pseudonyme (objectif.ts), règle du pseudonyme (pseudonyme.ts)
  styles/       theme (variables), composants, accueil, exercice, justification, progression, carte, objectif,
                aide, compte, assistant
  *.test.ts     tests Vitest, à côté du module testé
  config.ts     adresse de l'API (Vite) ; réexporte reglages.ts
  reglages.ts   tous les autres réglages (dont la géométrie de la carte), partagés avec l'application mobile
  format.ts     pourcentages et libellés en français
```

## Apparence

Direction « carnet de progression » : papier clair pointillé, cartes arrondies, une couleur par sens
(violet pour agir, sauge pour « maîtrisé », miel pour « en cours », lavande pour la note du tuteur).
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
| Vitrine (`/`) | Page publique : accroche, scène animée, quatre étapes, fonctions, encart d'honnêteté, « Créer mon compte » ou « Me connecter » (en premier pour un navigateur déjà venu) | aucun |
| Connexion (`/connexion`, `/inscription`) | Onglets « Se connecter » et « Créer un compte » (pseudonyme unique, mot de passe, avertissement : mot de passe non récupérable) | `POST /sessions`, `POST /comptes` |
| Accueil (`/accueil`) | Après chaque connexion et par le menu : « Bienvenue » la première fois, « Bonjour » ou « Bonsoir » ensuite ; prochain défi, parcours, dernière réponse, conseil du jour, mode d'emploi | `GET /competences`, `GET /etat/{id}`, `GET /recommandations/{id}/apercu`, `GET /historique/{id}` |
| Exercice (`/exercice`) | Bandeau d'objectif, défi (compétence, difficulté, énoncé), note du tuteur (formule P2 en facteurs), prérequis proposés si un objectif est choisi (détour possible), éditeur, « Soumettre », résultat avec la maîtrise avant → après | `GET /recommandations/{id}[?objectif=]` (en détour : `/apercu`), `GET /exercices/{id}`, `GET /competences`, `GET /etat/{id}`, `POST /interactions` |
| Progression (`/progression`) | Chiffres clés, bandeau d'objectif, carte des 15 compétences du noyau reliées par leurs prérequis (anneau = maîtrise, fiche au clic avec « Travailler cette compétence », objectif et prérequis proposés marqués), « Pourquoi cet exercice ? » de la compétence touchée (prochain défi sinon), détail par compétence | `GET /competences`, `GET /etat/{id}`, `GET /recommandations/{id}/apercu[?objectif=]` |
| Profil (`/profil`) | Compte (date de création, résumé), objectif, changement de mot de passe, appareils connectés (session courante marquée, « Fermer », « Fermer les autres sessions », « Tout fermer »), historique des réponses (filtre « À revoir », code et énoncé dépliables), limites du démonstrateur (dépliables ; en bas de chaque écran jusqu'au 22/12/2026) | `GET /moi`, `GET /competences`, `GET /etat/{id}`, `GET /historique/{id}`, `POST /moi/mot-de-passe`, `GET /moi/sessions`, `POST /moi/sessions/{id}/fermer`, `POST /moi/deconnexion-autres`, `POST /moi/deconnexion-partout` |
| Correction (sur l'exercice) | « Voir la correction » (confirmation : l'exercice ne sera plus compté), solution de référence, « Essayer mon code (non compté) », « Valider sur un exercice similaire » | `POST /corrections`, `POST /essais`, `GET /corrections/{id}` |
| Thème (en-tête, tous les écrans) | Bouton ☾ / ☀ : mode sombre ou clair, gardé dans le stockage local (`CLE_STOCKAGE_THEME`) ; sans choix, suit le système ; l'éditeur Monaco change de thème avec la page (`styles/sombre.css`, `styles/bouton-theme.css`) | aucun |
| Mini-cours (avant chaque exercice) | Lecteur façon vidéo : phrase citée du tutoriel en sous-titre, exemple qui s'écrit dans une console ; lecture, pause, étapes, vitesse, « Passer le cours », « Commencer l'exercice » ; « Revoir le mini-cours » depuis l'exercice | `GET /cours/{competence}` |
| Assistant (tous les écrans) | Bouton « Assistant » (ou Alt + A) : tiroir d'aide (question, extraits cités du tutoriel ou abstention ; sans effet sur la progression) ; « Épingler » le garde ouvert d'un écran à l'autre | `POST /aide` |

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
gardé dans le navigateur, une clé par pseudonyme (`PREFIXE_STOCKAGE_OBJECTIF` de `reglages.ts`), et envoyé à l'API
(`?objectif=`). Le calcul (exercice de l'objectif, prérequis proposés) est fait par le backend : l'interface ne
parcourt pas le graphe elle-même. Un détour par un prérequis lit la recommandation par l'aperçu, pour ne pas
enregistrer deux fois celle de l'objectif. « Laisser le tuteur choisir » efface l'objectif.

**Parcours (PARCOURS-1, 22/12/2026).** La carte affiche, pour chaque compétence travaillée, le compteur
« réussis / total » lu dans `GET /etat` (`avancement`) ; une compétence quittée avant la fin par le choix d'un
objectif est entourée de pointillés et marquée « incomplète » (textes : `textes/parcours.ts`). La règle elle-même
(finir la compétence commencée) est appliquée par le backend ; « Pourquoi cet exercice ? » l'explique en mots.

**Première visite (ACCUEIL-1, 23/12/2026 ; remplacé par ACCUEIL-2, voir plus bas).** Un navigateur où aucune session n'a jamais été ouverte présente
l'accueil sur l'onglet « Créer un compte ». Juste après l'inscription, l'écran `/bienvenue` (`pages/Bienvenue.tsx`,
textes : `textes/bienvenue.ts`) explique le site en quatre étapes et propose de laisser le tuteur choisir ou
d'ouvrir la carte ; il n'est montré qu'une fois. Une session ouverte qui arrive sur l'accueil va à la bienvenue
s'il reste à la voir, sinon à l'exercice (il est marqué vu dès son affichage) : c'est `App.tsx` seul qui décide (la navigation du formulaire se
croisait avec la sienne et menait à la progression). Les deux marques sont gardées dans le navigateur
(`CLE_STOCKAGE_DEJA_VENU`, `PREFIXE_STOCKAGE_BIENVENUE` de `reglages.ts`, logique dans `session/bienvenue.ts`) ;
rien n'est envoyé à l'API.

**Note sous la carte (POURQUOI-1, 23/12/2026).** Toucher une compétence de la carte remplace « Pourquoi cet
exercice ? » par la note de l'exercice que le tuteur proposerait pour elle, lue par l'aperçu (rien n'est enregistré,
l'objectif ne change pas) ; « Travailler cette compétence » en fait l'objectif. Le prochain défi revient quand on
touche sa compétence (`components/JustificationChoisie.tsx`).

**Historique (HISTO-1, 23/12/2026).** La page Profil liste les dernières réponses comptées (`GET /historique`) :
date, verdict, compétence, exercice (et son origine pour une variante), marque « correction vue » ; dépliée, une
réponse montre l'énoncé et le code envoyé. « À revoir » ne garde que les réponses qui n'ont pas passé les tests.
Un essai fait dans le panneau de correction et un incident technique ne sont pas des réponses : ils n'y sont pas
(`components/HistoriqueReponses.tsx`, types : `types/historique.ts`).

**Vitrine et accueil (VITRINE-1, ACCUEIL-2, 23/12/2026).** `/` est une vitrine publique (`pages/Vitrine.tsx`) ; toute
connexion mène à l'accueil `/accueil` (`pages/AccueilApprenant.tsx`), aussi ouvert par « Accueil » dans le menu : salutation
selon la première visite et l'heure (`accueil/accueil.ts`), prochain défi lu par l'aperçu (rien n'est enregistré), parcours,
dernière réponse, conseil du jour. `/bienvenue` redirige vers `/accueil`. Les incidents de correction figurent dans
l'historique, marqués non comptés (HISTO-2) ; « Compétence bouclée ! » apparaît quand tous les exercices d'une
compétence sont réussis (FIN-1, `components/CompetenceTerminee.tsx`), sans la confondre avec la décision du tuteur.

**Assistant (ASSIST-1, 23/12/2026).** Non épinglé, il se referme aussi par un clic ailleurs dans la page ; la
question et la réponse restent quand on le rouvre. Épinglé, il reste ouvert. Le bouton « Copier » est posé dans
une barre au-dessus du code, pour ne plus recouvrir une longue ligne.

**Comptes (UI-2, 22/12/2026).** Le pseudonyme seul ne suffit plus : il ouvrait le carnet de quiconque tapait le
même nom. Chaque apprenant a un compte (pseudonyme unique à la casse près, mot de passe) et sa session ; le jeton
est gardé dans le navigateur (`CLE_STOCKAGE_SESSION`) et joint à chaque appel. L'API refuse les données d'un
compte sans sa session (401) ou avec celle d'un autre (403) ; une session refusée ou expirée ramène à l'accueil.
