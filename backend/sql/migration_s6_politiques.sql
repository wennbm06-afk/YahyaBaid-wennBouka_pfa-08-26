-- Migration S6 : renommage des politiques de recommandation R0, R1, R2 -> P0, P1, P2.
-- Décision du 03/12/2026 (docs/journal_decisions.md) : l'encadrant numérote ses recommandations R1 à R13.
--
-- Pourquoi une migration : schema.sql utilise CREATE TABLE IF NOT EXISTS ; une base créée en S5 garde donc
-- l'ancienne contrainte CHECK (R0, R1, R2) et refuserait les nouveaux noms.
-- Idempotente : StockagePostgres.initialiser() l'exécute après schema.sql, à chaque initialisation ; sur une
-- base neuve ou déjà migrée, elle supprime puis recrée la même contrainte et ne modifie aucune ligne.
-- Le nom recommandation_politique_check est celui que PostgreSQL donne à la contrainte de colonne de schema.sql.

ALTER TABLE recommandation DROP CONSTRAINT IF EXISTS recommandation_politique_check;

UPDATE recommandation
SET politique = CASE politique WHEN 'R0' THEN 'P0' WHEN 'R1' THEN 'P1' WHEN 'R2' THEN 'P2' END
WHERE politique IN ('R0', 'R1', 'R2');

ALTER TABLE recommandation
    ADD CONSTRAINT recommandation_politique_check CHECK (politique IN ('P0', 'P1', 'P2'));
