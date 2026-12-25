# Application mobile (Expo Go)

Application mobile du tuteur Python (PFA 08), ouverte avec **Expo Go** sur Android ou iPhone. Elle parle au même
backend que l'interface web, et seulement par son API HTTP. Plan : `docs/plan_mobile.md` (étapes MOBILE-1 à
MOBILE-4 faites, journal du 24/12/2026).

Après la connexion, quatre onglets (comme le menu du web) et l'**Assistant**, ouvert depuis la barre de titre de
chaque onglet.

| Écran | Contenu | Appels à l'API |
| --- | --- | --- |
| Connexion (`connexion`) | Onglets « Se connecter » et « Créer un compte », avertissement « mot de passe non récupérable » | `POST /sessions`, `POST /comptes` |
| Accueil (onglet) | « Bienvenue » la première fois, puis « Bonjour » ou « Bonsoir » ; prochain défi (« Relever le défi », « Choisir sur la carte »), parcours, dernière réponse, conseil du jour, mode d'emploi | `GET /competences`, `GET /etat/{id}`, `GET /recommandations/{id}/apercu`, `GET /historique/{id}` |
| Exercice (onglet) | Bandeau de l'objectif, mini-cours animé (lecture, pause, vitesse, « Passer »), énoncé, éditeur avec touches rapides, « Soumettre », résultat (estimation BKT avant → après), incident et « Renvoyer », « Voir la correction » et essai non compté, exercice similaire, détour par un prérequis, « Compétence bouclée », « Pourquoi cet exercice ? » | `POST /recommandations`, `GET /exercices/{id}`, `GET /cours/{competence}`, `POST /interactions`, `POST /corrections`, `GET /corrections/{id}`, `POST /essais` |
| Progression (onglet) | Chiffres, carte des compétences (toucher un nœud ouvre sa fiche ; « Travailler cette compétence » en fait l'objectif), note du tuteur de la compétence touchée, détail par compétence | `GET /competences`, `GET /etat/{id}`, `GET /recommandations/{id}/apercu` |
| Profil (onglet) | Compte, objectif, raccourcis, changement du mot de passe, appareils connectés (ce téléphone : « Application mobile »), historique des réponses (« À revoir »), limites du démonstrateur, « Se déconnecter » | `GET /moi`, `POST /moi/mot-de-passe`, `GET /moi/sessions`, `POST /moi/sessions/{id}/fermer`, `POST /moi/deconnexion-autres`, `POST /moi/deconnexion-partout`, `GET /historique/{id}`, `POST /sessions/deconnexion` |
| Assistant (`assistant`) | Question libre ; réponse tirée du tutoriel officiel, mise en forme (« Copier » sur le code), toujours avec ses sources ; l'exercice ouvert est joint depuis l'onglet Exercice | `POST /aide` |

Le thème (clair ou sombre) se change par le bouton ☾ / ☀ de la barre de titre, comme sur le web ; le choix est
gardé sur le téléphone, et sans choix l'application suit le thème du téléphone. Les onglets restent ouverts quand on en change : le code tapé
est gardé ; l'accueil, la carte et le profil sont relus à chaque retour.

### Différences avec le web

- **Une colonne** : l'énoncé, puis l'éditeur et le résultat, puis la correction et « Pourquoi cet exercice ? ».
- **Éditeur** : pas de coloration syntaxique ; à la place, une rangée de touches rapides au-dessus du clavier (`⇥`
  pour indenter, `:`, parenthèses, crochets, guillemets…) et l'indentation reprise après un retour à la ligne (un
  niveau de plus après `:`). Réglages : `src/reglagesMobile.ts`.
- **Assistant** : un écran ouvert par-dessus les onglets, au lieu du tiroir flottant (pas de raccourci clavier).
  « Épingler » le garde ouvert en bas de l'écran, au-dessus des onglets, d'un onglet à l'autre (pas de place pour
  deux colonnes) ; « Détacher » le rouvre par-dessus, ✕ le ferme. Le choix est gardé sur le téléphone.
- **Limite propre au téléphone**, affichée dans Profil : l'API est jointe en HTTP sur le Wi-Fi local (voir plus bas).

## Lancer

1. **L'API, ouverte sur le Wi-Fi** (depuis la racine du dépôt) :

   ```bash
   PFA08_HOTE_API=0.0.0.0 bash backend/scripts/demarrer_demo.sh
   ```

   ou `uvicorn --app-dir backend/src pfa08.api.app:app --host 0.0.0.0 --port 8000`. Sous Windows, le pare-feu peut
   demander d'autoriser Python sur les **réseaux privés** : accepter. **Limite** : en HTTP, le mot de passe et le
   jeton de session circulent en clair sur le Wi-Fi ; à réserver à un réseau de confiance.

2. **L'adresse du poste**, vue du téléphone : `ipconfig` (Windows), ligne « Adresse IPv4 » du Wi-Fi, par exemple
   `192.168.1.20`. Copier `.env.example` en `.env.local` (non versionné) et y mettre `http://<adresse>:8000`.

3. **L'application** :

   ```bash
   cd mobile
   npm install          # une fois
   npm start            # affiche un QR code
   ```

   Sur le téléphone, connecté au même Wi-Fi : ouvrir **Expo Go** et scanner le QR code (Android : depuis Expo Go ;
   iPhone : avec l'appareil photo).

## Organisation

- `app/` : un fichier par écran (expo-router) ; `app/(onglets)/` : les quatre onglets et leur barre.
- `src/` : configuration (`config.ts`, `reglagesMobile.ts`), client HTTP, session (trousseau chiffré du téléphone),
  objectif choisi et dernier onglet (contextes), thème, composants (`composants/exercice/`, `carte/`, `profil/`),
  saisie du code (`editeur/saisie.ts`), identifiants aléatoires (`outils/`), textes propres au mobile.
- **Code partagé avec le web**, importé tel quel depuis `frontend/src` : types, textes, appels de l'API (routes),
  formats, chargement de l'exercice (`pages/donneesExercice.ts`), calcul de l'animation des mini-cours, mise en
  forme des réponses de l'assistant, disposition et lecture de la carte (`carte/`), « Pourquoi cet exercice ? »,
  règles des formulaires de compte et de mot de passe, message d'un essai, tracés des pictogrammes (`icones/`),
  règle de l'objectif. Un texte, une route ou une règle ne s'écrit qu'une fois.
- **Deux fichiers du web sont remplacés** par leur équivalent mobile (`metro.config.js`) : `config.ts` (l'adresse de
  l'API vient de `EXPO_PUBLIC_URL_API`) et `api/client.ts` (même contrat ; en-tête « PFA08Mobile », que le backend
  affiche « Application mobile · Android » dans « Appareils connectés »).

## Vérifier

```bash
npm run verifier     # TypeScript, sans variable ni paramètre inutilisé
npm run tester       # tests des fonctions propres au mobile (node --test) : en-tête, saisie du code, identifiants
```

Les règles partagées sont testées côté web (`cd frontend && npx vitest run`). L'essai sur un vrai téléphone, dans
Expo Go, se fait à la main : un test passé par un script n'est pas un élève, et aucune capture d'écran du téléphone
n'est jointe ici (elles se prennent sur l'appareil).
