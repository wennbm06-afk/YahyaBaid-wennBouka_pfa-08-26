# PFA 08 — Tuteur pédagogique intelligent (EMSI, 2026–2027)

BAID Yahya · BOUKA WENN — encadrant : Pr. Mohammed MESTARI

Suivi des connaissances (K0, BKT, puis DKT), recommandation d'exercices Python et assistant RAG.

## Reproduire les résultats (S2-S3 ≈ 6 min, S4 ≈ 30 min sur 2 cœurs CPU)

```bash
python -m venv .venv && source .venv/bin/activate      # Windows : .venv\Scripts\activate
pip install -r requirements.txt
# Données (83 Mo) — vérifier l'empreinte SHA-256 indiquée dans configs/data.yaml
curl -L -o data/raw/assistments_2009_2010_skill_builder_original.csv \
  https://raw.githubusercontent.com/CAHLR/pyBKT-examples/master/data/as.csv

python -m pytest -q                     # 58 tests (dont 6 PostgreSQL, ignorés sans serveur) : graphe, données, BKT, DKT, causalité, recommandation, API
python scripts/check_graph.py           # S2 : vérification du graphe + figure
python scripts/run_audit_and_split.py   # S2 : audit, nettoyage, manifestes de partition
python scripts/run_kt_experiments.py    # S3 : K0a, K0b, BKT (≈ 5 min)
python scripts/bootstrap_ci.py          # S3 : intervalles de confiance
python scripts/plot_tranches.py         # S3 : figure par longueur d historique
python -u scripts/run_dkt.py            # S4 : DKT, grille sur validation puis test (≈ 17 min)
python scripts/evaluate_s4.py           # S4 : comparaison, bootstrap 2 000, calibration, tranches
python -u scripts/run_dkt.py --sous-ensemble mono && python scripts/run_sensibilite_mono.py   # S4 : sensibilité (b)
python scripts/run_recommandation.py    # S5 : R0, R1, R2 sur les scénarios de contrôle S1-S8
python scripts/run_simulation.py 150    # S5 : apprenants simulés indépendants de BKT (+ 400 : exploratoire)
python scripts/audit_ordre_fenetres.py ordre | evaluation | entrainer 100 | entrainer 400 | resume   # S5 : R5
python scripts/metriques_secondaires.py # S5 : métriques par commande et par apprenant (descriptives)
bash scripts/pg_local.sh                # S5 : tests de persistance sur un PostgreSQL temporaire
# ou toute la chaîne dans un environnement neuf : [COMPLET=1] bash scripts/rejeu.sh   (voir docs/rejeu.md)
```

## Arborescence

```
configs/          data.yaml, kt.yaml (toutes les constantes : graine, bornes, grilles)
domain_model/     competences.yaml (20 fiches), prerequis.yaml (arcs typés), exercises/
src/pfa08/        domain_model/, data/, knowledge_tracing/, evaluation/, api/
scripts/          points d'entrée reproductibles
tests/            tests unitaires et d'intégration
sql/schema.sql    schéma PostgreSQL du démonstrateur
docs/             architecture, note BKT, journal des décisions
reports/          sorties générées (audit, graphe, k0, bkt, figures)
data/             raw/ (non versionné), processed/, splits/ (manifestes versionnés)
```
