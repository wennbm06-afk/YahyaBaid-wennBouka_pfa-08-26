# Licences et autorisations du corpus

Vérifié le 03/11/2026. Ce document n'est pas un avis juridique : la décision revient à
l'encadrant et, pour les manuels, aux constructeurs.

## 1. Ce que disent les sources

| Source | Statut constaté | Conséquence pour MaintiDoc |
|---|---|---|
| Manuels Honda (hondamotopub.com, motos.honda.es) | Conditions du site : contenus protégés par le droit d'auteur, « ne peuvent pas être copiés, reproduits, modifiés ou diffusés sans la permission de Honda » ; impression limitée à 1 exemplaire par produit. Manuels : reproduction soumise à autorisation écrite | Autorisation écrite nécessaire avant d'indexer les PDF |
| Manuels Jeep (vehicleinfo.mopar.com) | « © FCA US LLC. All Rights Reserved. Tous droits réservés. » | Autorisation écrite nécessaire avant d'indexer les PDF |
| OBDex (codes OBD-II) | Données CC0-1.0 (domaine public), code MIT | Libre, citer la source par courtoisie |
| Wikimedia Commons (pictogrammes, photos) | Licence par fichier ; les scripts ne gardent que CC0, domaine public, CC BY, CC BY-SA | Libre avec attribution (auteur + licence dans `attribution.json`) ; CC BY-SA : partage dans les mêmes conditions |
| Documents synthétiques (PROC, GUIDE, POL, INT, NOTE) | Rédigés pour le projet | Libres d'usage pour l'équipe |

Indexer un PDF dans un RAG revient à le copier : découpage en passages, stockage dans MinIO,
embeddings, affichage d'extraits dans les citations. C'est une reproduction partielle. Le sujet
l'anticipe : « Les documents sont synthétiques ou réutilisés avec autorisation. »

## 2. Règle appliquée dans le kit

- Chaque manuel porte `permission: a_demander` dans `sources.yaml` et dans le manifeste.
- `validate_corpus.py` signale tout document dont la permission n'est ni `accordee` ni `non_requise`.
- **Le pipeline d'ingestion (semaine 2) doit exclure ces documents de l'index** tant que la réponse écrite n'est pas reçue. Passer alors le champ à `accordee` et archiver la réponse dans `docs/autorisations/`.
- Les PDF des manuels restent hors du dépôt Git (`.gitignore`).

## 3. Plan B si l'autorisation n'arrive pas à temps

Sans les manuels : 23 documents synthétiques, 5 fiches OBD et 1 planche de pictogrammes, soit
29 documents, un de moins que les 30 demandés. Pour compléter :

1. Rédiger 4 à 7 **fiches modèle synthétiques**, une par véhicule (Compass, Renegade, Wrangler, PCX125, SH150i, SH300i, MSX125). Elles reformulent avec vos propres mots les **faits techniques** utiles (comportement des témoins, intervalles, conditions de démarrage) et donnent la référence de la page d'origine. Les faits eux-mêmes ne sont en général pas protégés, contrairement au texte et aux illustrations ; faites valider cette approche par l'encadrant.
2. Ne reproduire aucune illustration de manuel : utiliser les pictogrammes Commons et vos photos.

## 4. Messages prêts à envoyer

### 4.1 À l'encadrant

**Objet : Projet MaintiDoc - validation du corpus et de l'usage des manuels constructeur**

Bonjour [Nom de l'encadrant],

Pour le projet intégrateur MaintiDoc, nous avons retenu la maintenance des Jeep Compass,
Renegade et Wrangler, et des deux-roues Honda PCX125, SH150i, SH300i et MSX125.

Le corpus prévu compte 40 documents :
- 11 manuels publics des constructeurs ;
- 23 procédures et guides synthétiques que nous avons rédigés ;
- 5 fiches de codes OBD-II issues d'une base sous licence CC0 ;
- une planche de pictogrammes Wikimedia Commons sous licence libre.

Les conditions d'utilisation de Honda et de Jeep (FCA US / Stellantis) réservent tous les droits
sur leurs manuels. Nous avons donc écrit aux deux constructeurs. En attendant leur réponse, les
manuels restent exclus de l'index et hors de notre dépôt Git.

Pouvez-vous nous confirmer que cette démarche vous convient ? Si les autorisations n'arrivent pas
à temps, accepteriez-vous un corpus composé uniquement de documents synthétiques et de sources
sous licence libre, complété par des fiches modèle reformulées citant les pages des manuels ?

Cordialement,
[Noms de l'équipe] - EMSI Casablanca, 4e année IA et Data Science

### 4.2 À Honda (Honda Motor Europe via la page « Licence » de hondamotopub.com, ou Honda Maroc)

**Objet : Demande d'autorisation - usage pédagogique de manuels du conducteur (projet étudiant)**

Madame, Monsieur,

Étudiants en 4e année d'ingénierie (IA et Data Science) à l'EMSI Casablanca, nous réalisons un
prototype académique d'assistant documentaire pour la maintenance, sans but commercial.

Nous souhaiterions utiliser les manuels du conducteur suivants :
- PCX125 (réf. 33K1YC100) ;
- SH125i/SH150i 2024 ;
- SH300A/SH300i 2019 (réf. 33K53L20) ;
- SH300 2011 (réf. 35KTW600, édition espagnole) ;
- MSX125 2021.

L'usage serait le suivant :
- indexation privée, non diffusée publiquement ;
- affichage de courts extraits avec la référence de la page ;
- démonstration devant le jury de soutenance uniquement.

Les documents ne seraient ni redistribués ni publiés en ligne, et seraient supprimés à la fin du
projet.

Pourriez-vous nous indiquer si cet usage peut être autorisé, et à quelles conditions ?

Avec nos remerciements,
[Noms] - EMSI Casablanca - [adresse e-mail de l'équipe]

### 4.3 À Jeep / Stellantis (Jeep Maroc, via le formulaire de contact du site officiel)

**Objet : Demande d'autorisation - usage pédagogique des manuels du propriétaire Jeep**

Madame, Monsieur,

Étudiants à l'EMSI Casablanca, nous réalisons un prototype académique, non commercial,
d'assistant documentaire pour la maintenance automobile.

Les manuels du propriétaire publiés sur vehicleinfo.mopar.com sont protégés (« © FCA US LLC.
Tous droits réservés »). Nous sollicitons donc votre autorisation pour utiliser les manuels
suivants :
- Jeep Compass 2026 et 2017 (éditions françaises) ;
- Jeep Compass 2023 (édition anglaise) ;
- Jeep Renegade 2023 et 2018 (éditions anglaises) ;
- Jeep Wrangler 2024 (édition anglaise).

Si vous disposez des éditions françaises correspondant aux véhicules vendus au Maroc, nous les
utiliserions de préférence.

L'usage serait strictement limité à une indexation privée et à l'affichage de courts extraits avec
leur référence de page, pendant la soutenance. Il n'y aurait ni diffusion publique ni traduction.

Nous restons à votre disposition pour toute précision.

Cordialement,
[Noms] - EMSI Casablanca - [adresse e-mail de l'équipe]
