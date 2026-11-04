# Photos terrain (tableaux de bord) - à constituer par l'équipe

Le sujet prévoit 30 scénarios « question nécessitant une image » et une comparaison avec une
version texte seul. Aucune base publique ne fournit de photos de vos véhicules avec des voyants
annotés de façon fiable : prenez-les vous-mêmes.

## Règles

- Uniquement des véhicules dont vous avez l'autorisation du propriétaire.
- **Aucune plaque d'immatriculation, aucun visage, aucun document personnel lisible** (flouter sinon).
- Supprimer les métadonnées EXIF (position GPS) avant de partager.
- Viser 40 à 60 photos : environ moitié voiture, moitié moto/scooter.

## Variété utile pour l'évaluation

| Cas | Pourquoi |
|---|---|
| Autotest au contact (tous voyants allumés) | Le modèle doit comprendre que ce n'est pas une panne |
| Un seul voyant orange ou rouge | Cas nominal |
| Photo floue, reflet, contre-jour | Doit déclencher une demande de clarification |
| Tableau de bord recadré sans le modèle identifiable | Doit déclencher « Pouvez-vous préciser le modèle ? » |
| Voyant ABS moto à l'arrêt | Piège voiture/moto (GUIDE-C-02) |

## Annotation

Remplir `labels.csv` (une ligne par photo). Le champ `expected_doc_ids` sert de vérité terrain
pour Recall@5 / nDCG@5.
