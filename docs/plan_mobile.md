# Plan de la version mobile (Expo Go) — MOBILE-0

Écrit le 24/12/2026, à la demande du binôme (« adapte le projet pour une version mobile avec Expo Go »). Réalisation
demandée le 24/12/2026 (« fais le plan mobile ») ; avancement : MOBILE-1 à MOBILE-4 faits (journal ; MOBILE-2 à 4 enchaînées à la demande du binôme). Chaque étape suit les règles de S8 (une étape à la fois, résumé,
tests, journal, validation).

## 1. But et limites

- Une application mobile, ouverte avec **Expo Go** (Android ou iPhone), qui parle au **même backend** que
  l'interface web et **seulement par l'API HTTP**. Aucun changement de la logique du tuteur (S1 à S7), du modèle BKT,
  de la recommandation ni de RAG.
- L'interface web reste l'interface de référence ; elle n'est pas réécrite.
- Le démonstrateur reste sur K_ref, comme aujourd'hui.

## 2. Architecture

| Élément | Choix | Raison |
| --- | --- | --- |
| Dossier | `mobile/`, à côté de `backend/` et `frontend/` | séparation gardée : trois parties, une API |
| Outil | Expo (dernière version prise en charge par Expo Go), TypeScript, `expo-router` | Expo Go n'ouvre que la version courante du SDK |
| Code partagé | `frontend/src/types`, `frontend/src/textes`, `format.ts`, `accueil/accueil.ts` importés tels quels (Metro : `watchFolders`) | pas de copie : un texte ou un type changé l'est pour les deux interfaces ; ces fichiers sont du TypeScript pur, sans navigateur |
| Client HTTP | `mobile/src/api/` : même rôle que `frontend/src/api/`, adresse lue dans `EXPO_PUBLIC_URL_API` | le client web lit l'adresse par `import.meta.env` (Vite), que Metro ne connaît pas |
| Session | jeton gardé par `expo-secure-store` (trousseau chiffré du téléphone) | `localStorage` n'existe pas sur mobile ; un jeton ne doit pas être gardé en clair |
| Éditeur de code | champ texte multiligne à police fixe, sans correction automatique ni majuscule, bouton « ⇥ » (4 espaces) | Monaco ne fonctionne pas dans React Native ; un clavier de téléphone n'a pas de tabulation |
| Carte des compétences | `react-native-svg` (inclus dans Expo Go) | même dessin que la carte web |

## 3. Réseau et sécurité

- Le téléphone et le poste doivent être sur **le même réseau Wi-Fi**. L'API doit écouter sur l'adresse du poste
  (`--host 0.0.0.0`) et non plus seulement sur `127.0.0.1` ; le pare-feu de Windows doit l'autoriser sur le port 8000.
  `demarrer_demo.sh` recevra une option pour cela (`PFA08_HOTE_API`), **désactivée par défaut**.
- **Limite à dire** : en HTTP sur le Wi-Fi, le mot de passe à la connexion et le jeton de session circulent en clair
  sur le réseau local. C'est acceptable pour une démonstration sur un réseau de confiance, pas au-delà (HTTPS hors du
  périmètre du PFA). Ce point irait dans les limites affichées dans Profil.
- CORS ne s'applique pas à une application native : aucune adresse à ajouter côté backend.
- L'adresse de l'API (par exemple `http://192.168.1.20:8000`) va dans `mobile/.env.local`, non versionné.
- **Appareils connectés (SESSIONS-1)** : l'application mobile n'envoie pas l'en-tête d'un navigateur, et la session
  s'afficherait « appareil inconnu ». Une petite modification du backend reconnaîtrait l'en-tête de l'application
  (« PFA08 mobile · Android » ou « · iOS »), avec 1 test.

## 4. Étapes proposées

| Étape | Contenu | Vérification |
| --- | --- | --- |
| MOBILE-1 | Projet `mobile/`, configuration, code partagé, client HTTP, session sécurisée ; écrans Connexion et Inscription (avec avertissement MDP-1) et Accueil (`/accueil` : salutation, prochain défi, parcours, dernière réponse, conseil) ; reconnaissance de l'appareil (backend) | TypeScript, tests (jest-expo) ; le binôme ouvre l'application dans Expo Go |
| MOBILE-2 | Exercice : mini-cours, énoncé, éditeur, « Soumettre », résultat (estimation BKT avant → après), incident, « Voir la correction », exercice similaire, « Compétence bouclée » | idem |
| MOBILE-3 | Progression (carte, objectif, « Pourquoi cet exercice ? »), Profil (compte, mot de passe, appareils connectés, historique, limites), assistant (`POST /aide`) ; mode sombre selon le système | idem |
| MOBILE-4 | Documentation (README, captures), option réseau de `demarrer_demo.sh`, limite « HTTP en clair » dans Profil | relecture |

## 5. Ce qui ne peut pas être vérifié ici

Je peux contrôler les types, lancer les tests et ouvrir la version web d'Expo dans un navigateur, mais **pas un vrai
téléphone** : l'essai dans Expo Go (scanner le QR code) est à faire par le binôme, à chaque étape.

## 6. Décisions demandées au binôme

1. **Valider ce plan**, ou en retirer des écrans pour une première version (par exemple MOBILE-1 et MOBILE-2 seulement).
2. **Accepter l'exposition de l'API sur le réseau local** pendant les essais, avec la limite « HTTP en clair » du § 3.
3. **Accepter la petite modification du backend** qui reconnaît l'application dans « Appareils connectés ».
