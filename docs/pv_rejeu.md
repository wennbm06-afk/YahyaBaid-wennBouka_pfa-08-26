# Procès-verbal de rejeu — PFA 08, tuteur pédagogique intelligent

> Préparé le 16/12/2026 (S8, étape A4 ; action critique E1 de l'expertise S7). **Non signé, non daté** :
> les champs de signature et de date restent vides tant que les personnes concernées ne les ont pas remplis.
> Un champ marqué « à fournir » est une information que le dépôt ne contient pas.

## 1. Objet

Attester qu'une archive autonome du projet, prise à un commit identifié, permet de vérifier les artefacts
de preuve : (1) par leurs empreintes SHA-256 ; (2) par régénération, comparée avec des tolérances fixées
avant la régénération (`backend/configs/rejeu.yaml`, écrit le 16/12/2026).

## 2. Révision concernée

| Élément | Valeur |
|---|---|
| Rejeu retenu par le binôme | 10/12/2026, révision `4ce845bcfd8e513aad8d31a71553b2aa93df5c1b` (`4ce845b`) |
| Journal de ce rejeu dans le dépôt | **aucun** : le seul rejeu journalisé est celui du 23/11/2026 (`reports/rejeu/`, `environnement.txt` : Python 3.13.18, Linux x86_64) |
| Machine et environnement du rejeu du 10/12 | à fournir |
| Résultat du rejeu du 10/12 | à fournir |

## 3. Archive autonome

Commande : `python backend/scripts/archiver.py creer 4ce845bcfd8e513aad8d31a71553b2aa93df5c1b <dossier>`.
L'archive contient les fichiers versionnés du commit, `INVENTAIRE_SHA256.csv`, `VERSIONS.txt` et
`LISEZMOI_ARCHIVE.md`. Son empreinte change à chaque création (`VERSIONS.txt` porte la date de création) :
c'est l'empreinte de l'exemplaire remis qui fait foi.

| Élément | Valeur |
|---|---|
| Fichier remis | à fournir (nom et support de conservation) |
| SHA-256 de l'exemplaire remis | à fournir |

## 4. Niveau 1 — empreintes (exécuté le 16/12/2026 sur une archive de `4ce845b`)

Commande : `python backend/scripts/archiver.py verifier <archive.zip>`.

| Contrôle | Résultat |
|---|---|
| Intégrité : 175 fichiers comparés à l'inventaire | 0 anomalie |
| Empreintes historiques (`reports/rejeu/empreintes.csv`, 37 fichiers, état du 30/11/2026) | 34 identiques ; 1 différent ; 2 absents |
| Différent | `configs/recommandation.yaml` : modifié en S6 (commit `cc868de`, politiques renommées P0-P2, journal du 03/12/2026) |
| Absents de l'archive | `data/raw/…skill_builder_original.csv` et `data/processed/interactions.csv` : non versionnés ; à contrôler après régénération (niveau 2) |

## 5. Niveau 2 — régénération

Commandes : `archiver.py preparer`, puis `bash backend/scripts/rejeu.sh` dans la copie, puis `archiver.py comparer`
(détail dans `LISEZMOI_ARCHIVE.md`). Durée annoncée : environ 35 minutes, plus l'installation et le
téléchargement des données brutes.

| Élément | Valeur |
|---|---|
| Exécuté | **non** : campagne longue, soumise à l'accord du binôme |
| Date, machine, versions | à fournir après exécution |
| Fichiers comparés, écarts, fichiers non versionnés | à fournir après exécution |

## 6. Non-régression de l'API

Commande : `python backend/scripts/instantane_api.py comparer` (38 appels de `backend/configs/instantane_api.yaml`
et schéma OpenAPI ; instantané dans `reports/rejeu/api/`). L'instantané a été pris le 16/12/2026 sur la
révision de travail de S8, et non sur `4ce845b` : les routes `/competences`, `/exercices` et le mode objectif
sont postérieurs. Rejoué le même jour : 38 appels, 0 écart.

## 7. Réserves

- Le rejeu du 10/12/2026 n'a laissé aucun journal dans le dépôt ; ce PV ne peut pas en attester le contenu.
- Les versions de `VERSIONS.txt` sont celles de la machine qui crée l'archive, pas celles du rejeu.
- `rejeu.sh` suppose Linux (environnement virtuel avec `bin/pip`) ; sous Windows, il n'a pas été exécuté.

## 8. Signatures

| Rôle | Nom | Date | Signature |
|---|---|---|---|
| Binôme |  |  |  |
| Binôme |  |  |  |
| Encadrant |  |  |  |
