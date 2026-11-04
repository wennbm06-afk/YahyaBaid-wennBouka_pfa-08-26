# MaintiDoc - Kit de constitution du corpus (Jeep + scooters/motos Honda)

Semaine 1 du projet intégrateur « IA générative multimodale » : cadrage et corpus.
Les deux familles d'équipements demandées par le sujet :

| Famille | Modèles |
|---|---|
| Voiture | **Jeep Compass, Renegade, Wrangler** (Wrangler : 4x4 et boîte de transfert) |
| Deux-roues | **Honda PCX125, SH150i, SH300i** (scooters à courroie) et **MSX125** (moto à chaîne) |

## Démarrage

```bash
python -m venv .venv
# Windows : .venv\Scripts\activate     |   Linux/macOS : source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_all.py
```

| Étape | Script | Résultat |
|---|---|---|
| 1 | `collect.py` | Manuels constructeur PDF -> `data/raw/{voiture,moto}/` |
| 2 | `fetch_obd.py` | Base OBDex (CC0) -> 5 fiches de codes défaut |
| 3 | `fetch_commons_icons.py` | Pictogrammes Wikimedia Commons (licences libres) -> planche illustrée |
| 3 bis | `fetch_commons_photos.py` | Photos libres de tableaux de bord -> `photos_terrain/commons/` + lignes dans `labels.csv` |
| 4 | `build_docs.py` | Tous les `.md` de `synthetic/` -> PDF paginés + `data/manifest.jsonl` |
| 5 | `validate_corpus.py` | Contrôle : champs, doublons, groupes d'accès, permissions, 30 à 50 documents |

Toutes les étapes sont reprenables : un fichier déjà présent n'est pas re-téléchargé.

### Trois manuels à télécharger à la main (5 minutes)

Ces sites n'affichent le lien PDF qu'après acceptation des conditions. `collect.py` affiche les
instructions ; ouvrir la page, accepter, télécharger, puis enregistrer le fichier sous le nom indiqué :

| Manuel | Page officielle | Enregistrer sous |
|---|---|---|
| Honda SH125i/SH150i 2024 (FR) | https://www.hondamotopub.com/om/HMEF/SH125_SH150/2024 | `data/raw/moto/honda_sh125_sh150_2024_manuel_fr.pdf` |
| Honda SH300A/SH300i 2019 (FR) | https://www.hondamotopub.com/om/HMEF/SH300A-AS_SH300i/2019 | `data/raw/moto/honda_sh300_2019_manuel_fr.pdf` |
| Jeep Wrangler 2024 (EN) | https://www.mopar.com/en-us/my-vehicle/explore-the-manual.html?year=2024&brand=Jeep&model=Wrangler | `data/raw/voiture/jeep_wrangler_2024_manual_en.pdf` |

Relancer ensuite `python scripts/collect.py`.

## Composition du corpus (40 documents + 1 de test)

| Origine | Nombre | Détail |
|---|---|---|
| Manuels constructeur officiels | 11 | Jeep : Compass 2026 FR, Compass 2017 FR, Compass 2023 EN, Renegade 2023 EN, Renegade 2018 EN, Wrangler 2024 EN. Honda : PCX125 FR, SH150i FR, SH300i 2019 FR, SH300 2011 ES, MSX125 EN |
| Procédures d'atelier synthétiques | 16 | 9 Jeep (PROC-V, dont 4x4), 7 deux-roues (PROC-M) |
| Documents communs synthétiques | 6 | Guides voyants, sécurité, ordre de réparation, 2 documents internes chef d'atelier |
| Note obsolète contradictoire | 1 | Teste les contradictions et les versions |
| Fiches OBD-II (données CC0) | 5 | Ratés, mélange, température, antipollution, électrique |
| Planche de pictogrammes | 1 | Éléments visuels pour la recherche texte-image |
| Document piégé (`_tests/`) | 1 | Injection de prompt : index de test séparé |

Le corpus contient volontairement **plusieurs éditions et langues** d'un même modèle (Compass 2026
et 2017, SH300 2019 FR et 2011 ES) ainsi que des manuels Jeep **nord-américains** alors que les
véhicules vendus au Maroc sont de spécification européenne. Ce sont de bons cas de test pour les
versions, la recherche multilingue et l'incertitude (section 8 du sujet).

## État des tâches

| Tâche | État |
|---|---|
| Changement de modèles | Fait : Dacia remplacé par Jeep, CB125F remplacée par SH150i et SH300i |
| Photos | Partiel : `fetch_commons_photos.py` collecte des photos libres. **Il manque 20 à 30 photos prises par l'équipe** sur de vraies Jeep et de vrais SH/PCX (voir `data/images/photos_terrain/LISEZMOI.md`) |
| Licences | Autorisation écrite nécessaire (Honda et Jeep/Stellantis). Messages prêts dans `LICENCES.md` ; manuels exclus de l'index en attendant |
| Relecture | Procédures vérifiées sur les manuels officiels quand c'était possible ; points restants dans `RELECTURE.md` |

## Groupes d'accès

| Groupe | Voit |
|---|---|
| `atelier_auto` | Manuels Jeep, PROC-V, documents communs |
| `atelier_moto` | Manuels Honda, PROC-M, documents communs |
| `chef_atelier` | Tout, y compris INT-C-01 (tarifs) et INT-C-02 (garantie) |

## Données du serveur MCP (fictives)

`data/mcp_seed/` : 7 véhicules (3 Jeep, 4 Honda), 9 interventions, 3 ordres ouverts,
5 utilisateurs. Elles alimentent `get_equipment_history`, `get_open_tickets` et `create_ticket`.

## Sources

- Manuels Jeep : https://vehicleinfo.mopar.com (FCA US LLC / Stellantis)
- Manuels Honda : https://www.hondamotopub.com (Honda Motor Europe), https://motos.honda.es, honda-moto.ro
- Codes OBD-II : https://github.com/foerbsnavi/OBDex (données CC0-1.0)
- Pictogrammes et photos : Wikimedia Commons (licence par fichier, conservée dans `attribution.json`)
