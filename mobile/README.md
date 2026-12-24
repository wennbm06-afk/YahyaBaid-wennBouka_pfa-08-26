# Application mobile (Expo Go)

Application mobile du tuteur Python (PFA 08), ouverte avec **Expo Go** sur Android ou iPhone. Elle parle au même
backend que l'interface web, et seulement par son API HTTP. Plan : `docs/plan_mobile.md`. Étape en cours : MOBILE-1.

| Écran | Contenu | Appels à l'API |
| --- | --- | --- |
| Connexion (`connexion`) | Onglets « Se connecter » et « Créer un compte », avertissement « mot de passe non récupérable » | `POST /sessions`, `POST /comptes` |
| Accueil (`accueil`) | « Bienvenue » la première fois, puis « Bonjour » ou « Bonsoir » ; prochain défi, parcours, dernière réponse, conseil du jour, mode d'emploi, « Se déconnecter » | `GET /competences`, `GET /etat/{id}`, `GET /recommandations/{id}/apercu`, `GET /historique/{id}`, `POST /sessions/deconnexion` |

Les exercices, la carte, le profil et l'assistant arrivent aux étapes MOBILE-2 et MOBILE-3.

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

- `app/` : un fichier par écran (expo-router).
- `src/` : configuration, client HTTP, session (trousseau chiffré du téléphone), thème, composants, textes propres au
  mobile.
- **Code partagé avec le web**, importé tel quel depuis `frontend/src` : types, textes, appels de l'API (routes),
  formats, règles d'affichage (salutation, conseil du jour, « Pourquoi cet exercice ? »), règles du formulaire de
  compte et de la première visite. Un texte ou une route ne s'écrit qu'une fois.
- **Deux fichiers du web sont remplacés** par leur équivalent mobile (`metro.config.js`) : `config.ts` (l'adresse de
  l'API vient de `EXPO_PUBLIC_URL_API`) et `api/client.ts` (même contrat ; en-tête « PFA08Mobile », que le backend
  affiche « Application mobile · Android » dans « Appareils connectés »).

## Vérifier

```bash
npm run verifier     # TypeScript, sans variable ni paramètre inutilisé
npm run tester       # tests des fonctions propres au mobile (node --test)
```

Les règles partagées sont testées côté web (`cd frontend && npx vitest run`). L'essai sur un vrai téléphone, dans
Expo Go, se fait à la main.
