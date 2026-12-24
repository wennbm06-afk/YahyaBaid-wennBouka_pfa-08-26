-- Sessions visibles par leur titulaire (SESSIONS-1, 23/12/2026) : ajout seul, idempotent, exécuté par
-- StockagePostgres.initialiser après migration_comptes.sql. Deux colonnes facultatives sur session_compte :
--   appareil : libellé grossier « navigateur · système » (pfa08/comptes/sessions.py) ; ni l'en-tête User-Agent
--              complet ni l'adresse IP ne sont gardés ;
--   vue_le   : dernière activité connue de la session.
-- Une session ouverte avant cette migration garde NULL dans les deux colonnes (« appareil inconnu »).

ALTER TABLE session_compte ADD COLUMN IF NOT EXISTS appareil TEXT;
ALTER TABLE session_compte ADD COLUMN IF NOT EXISTS vue_le TIMESTAMPTZ;
