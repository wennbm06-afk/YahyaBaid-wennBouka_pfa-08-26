-- Corrections vues par les apprenants (étape CORR-1, 22/12/2026) : ajout seul, idempotent, exécuté par
-- StockagePostgres.initialiser après migration_comptes.sql. Aucune table existante n'est modifiée.
-- Un exercice dont l'apprenant a vu la correction n'est plus jamais compté pour lui (POST /interactions : 409).

CREATE TABLE IF NOT EXISTS correction_vue (
  apprenant    TEXT NOT NULL,
  exercice_id  TEXT NOT NULL,
  vue_le       TIMESTAMPTZ NOT NULL,
  PRIMARY KEY (apprenant, exercice_id)
);
