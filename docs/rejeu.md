# Dossier de rejeu (recommandation 1 de l'expertise S2-S3)

## Rejouer toute la chaîne

```bash
# 1. Données : télécharger le fichier dans data/raw/ (empreinte vérifiée par le script d'audit)
curl -L -o data/raw/assistments_2009_2010_skill_builder_original.csv \
  https://raw.githubusercontent.com/CAHLR/pyBKT-examples/master/data/as.csv
# 2. Chaîne complète dans un environnement neuf (≈ 35 min sur 2 cœurs CPU, plus l installation)
bash backend/scripts/rejeu.sh      # depuis la racine du dépôt
```

`backend/scripts/rejeu.sh` crée un environnement virtuel vide, installe `backend/requirements.txt` (versions figées),
puis exécute dans l'ordre : tests, graphe, audit et partition, K0a/K0b/BKT, DKT, évaluation S4,
sensibilité (b), empreintes. Chaque étape écrit son journal dans `reports/rejeu/NN_*.txt`.

## Ce qui doit être identique

| Artefact | Attendu |
|---|---|
| `data/raw/...csv` | SHA-256 `f22e3fb7…dbdc` (contrôlé par le script) |
| `data/processed/interactions.csv`, `data/splits/*.csv` | Empreintes identiques à `reports/rejeu/empreintes.csv` |
| Tests | Tous les tests passent : 340 au 18/12/2026, plus 21 tests PostgreSQL ignorés sans serveur, qui passent avec `backend/scripts/pg_local.sh` (40 tests au rejeu du 23/11) |
| Métriques K0a, K0b, BKT, DKT | Identiques à 10⁻⁴ près avec les versions de `backend/requirements.txt` |
| Noms dans `empreintes.csv` | Depuis le 11/12/2026, les fichiers de configuration y figurent sous `backend/configs/` et `backend/domain_model/` ; le rejeu du 23/11 les liste sous `configs/` et `domain_model/`. Comparer les empreintes fichier par fichier, selon la table de correspondance du journal |

## Delta direct et estimation bootstrap

- **Delta direct** : écart de métrique calculé une seule fois sur les 46 544 lignes de test.
  C'est l'estimation retenue.
- **Moyenne bootstrap** : moyenne des écarts sur B réplications où l'on tire des apprenants avec remise.
  Elle diffère légèrement du delta direct (en S3 : 0,0040 contre 0,0042) parce que chaque réplication
  repondère les apprenants ; elle sert seulement à décrire la distribution.
- **IC 95 %** : percentiles 2,5 % et 97,5 % des réplications.

Le script S3 `bootstrap_ci.py` affichait la moyenne bootstrap à la place de l'estimation directe ;
`evaluate_s4.py` et `backend/src/pfa08/evaluation/bootstrap.py` distinguent désormais les trois valeurs.

## Ordre des événements

Les traces sont ordonnées par `(user_id, order_id)`. `order_id` est un identifiant croissant documenté
comme chronologique par ASSISTments, mais ce n'est pas un horodatage mesuré : c'est une convention.
Les lignes d'une même commande (multi-compétences) forment un seul événement : même cible (vérifié,
0 incohérence sur 44 974 commandes), une seule prédiction par compétence à partir d'un état commun,
mise à jour après.

## Rejeu effectué le 23/11/2026

Environnement neuf (Python 3.13, Linux x86_64, 2 cœurs CPU), installé depuis `requirements.txt`.
Durée de la chaîne : 34 min (22:53 → 23:27 UTC), hors installation. Les 9 étapes se terminent sans erreur.
Sur 23 artefacts comparés, 21 sont identiques octet pour octet au premier passage
(`reports/rejeu/comparaison_empreintes.csv`). Les 2 autres ne diffèrent que par une date d'exécution
(`provenance.json`) et une durée (`resultats_s3.json`). Les métriques sont toutes identiques.

`backend/requirements-lock.txt` contient le `pip freeze` complet de cet environnement, dépendances indirectes
comprises (par exemple starlette 1.10.0, à l'origine d'un avertissement de dépréciation sans effet sur les tests). Ajout du 20/12/2026 : `psycopg==3.3.9` et `psycopg-binary==3.3.9`, déjà demandés par `requirements.txt` mais absents de ce relevé ; sans eux, un environnement neuf installé depuis le verrou ne peut pas lancer les tests PostgreSQL (`pg_local.sh`). Aucune autre ligne n'a changé.

## Archive autonome et contrôle à deux niveaux (S8, 16/12/2026)

`backend/scripts/archiver.py` produit une archive ZIP d'un commit complet (fichiers versionnés, inventaire
SHA-256, versions de la machine, `LISEZMOI_ARCHIVE.md`) et la contrôle à deux niveaux :

1. **empreintes** (`verifier`) : intégrité de chaque fichier par rapport à l'inventaire, puis comparaison avec
   `reports/rejeu/empreintes.csv`, chemins déplacés traduits ;
2. **régénération** (`preparer`, rejeu, `comparer`) : les sorties sont supprimées de la copie avant le rejeu,
   puis comparées à l'archive avec les tolérances de `backend/configs/rejeu.yaml`, fixées avant toute
   régénération.

Non-régression de l'API : `python backend/scripts/instantane_api.py comparer` (49 appels depuis le 24/12/2026, 46 du 20/12/2026, 42 du 17/12/2026, 38 avant ; et schéma OpenAPI,
instantané dans `reports/rejeu/api/`). Procès-verbal : `docs/pv_rejeu.md` (non signé).
