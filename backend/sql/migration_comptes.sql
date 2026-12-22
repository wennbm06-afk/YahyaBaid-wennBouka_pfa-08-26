-- Comptes des apprenants et sessions (étape UI-1, 22/12/2026) : ajout seul, idempotent, exécuté par
-- StockagePostgres.initialiser après schema.sql. Aucune table existante n'est modifiée.
-- Le pseudonyme est unique à la casse près (index sur lower) ; seul le haché scrypt du mot de passe et
-- l'empreinte SHA-256 du jeton de session sont conservés (pfa08/comptes/mots_de_passe.py).

CREATE TABLE IF NOT EXISTS compte (
  pseudonyme   TEXT PRIMARY KEY,
  hache        TEXT NOT NULL,
  cree_le      TIMESTAMPTZ NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS compte_pseudonyme_casse_idx ON compte (lower(pseudonyme));

CREATE TABLE IF NOT EXISTS session_compte (
  empreinte    TEXT PRIMARY KEY,                                     -- SHA-256 du jeton, jamais le jeton
  pseudonyme   TEXT NOT NULL REFERENCES compte (pseudonyme) ON DELETE CASCADE,
  cree_le      TIMESTAMPTZ NOT NULL,
  expire_le    TIMESTAMPTZ NOT NULL
);
CREATE INDEX IF NOT EXISTS session_compte_pseudonyme_idx ON session_compte (pseudonyme);
