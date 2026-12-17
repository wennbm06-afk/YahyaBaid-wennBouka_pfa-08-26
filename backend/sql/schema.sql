-- Schéma PostgreSQL du démonstrateur PFA 08 — v5
--   v2 (S5) : clé d'idempotence requete_id, persistance branchée ;
--   v3 (S6) : politiques renommées P0, P1, P2 (R0-R2 en S5) ; une base v2 existante est convertie par
--             backend/sql/migration_s6_politiques.sql, que StockagePostgres.initialiser() applique après ce fichier ;
--   v4 (S8, B2, 16/12/2026) : table incident_correction (ajout seul : une base v3 la reçoit au prochain démarrage) ;
--   v5 (S8, B3, 17/12/2026) : table emission_recommandation ; colonnes de version de etat_maitrise ajoutées par
--             backend/sql/migration_s8_versions.sql (appliquée après ce fichier, comme la migration S6).
-- Les traces publiques ASSISTments ne sont PAS chargées dans cette base : elles restent des
-- fichiers versionnés (data/), utilisés uniquement pour l'évaluation des modèles de suivi.

CREATE TABLE IF NOT EXISTS apprenant (
    apprenant_id     UUID PRIMARY KEY,
    pseudonyme       TEXT NOT NULL UNIQUE,          -- aucune donnée nominative
    cree_le          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS competence (
    competence_id    CHAR(3) PRIMARY KEY,           -- C01..C20
    nom              TEXT NOT NULL,
    niveau           SMALLINT NOT NULL CHECK (niveau BETWEEN 1 AND 4),
    noyau            BOOLEAN NOT NULL,
    version_ref      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS prerequis (
    source           CHAR(3) REFERENCES competence,
    cible            CHAR(3) REFERENCES competence,
    type             TEXT NOT NULL CHECK (type IN ('obligatoire','recommandee','approfondissement')),
    statut           TEXT NOT NULL CHECK (statut IN ('propose','valide','conteste')),
    justification    TEXT NOT NULL,
    PRIMARY KEY (source, cible),
    CHECK (source <> cible)
);

CREATE TABLE IF NOT EXISTS exercice (
    exercice_id      TEXT PRIMARY KEY,              -- EX-C05-01
    competence_id    CHAR(3) NOT NULL REFERENCES competence,
    difficulte       SMALLINT NOT NULL CHECK (difficulte BETWEEN 1 AND 3),
    type             TEXT NOT NULL,
    enonce           TEXT NOT NULL,
    tests            TEXT NOT NULL,
    statut           TEXT NOT NULL CHECK (statut IN ('a_valider','valide','retire')),
    version          TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS interaction (                          -- un événement = une réponse soumise
    interaction_id   BIGSERIAL PRIMARY KEY,
    requete_id       UUID NOT NULL UNIQUE,           -- clé d'idempotence : une requête rejouée n'est comptée qu'une fois
    apprenant_id     UUID NOT NULL REFERENCES apprenant,
    exercice_id      TEXT NOT NULL REFERENCES exercice,
    horodatage       TIMESTAMPTZ NOT NULL DEFAULT now(),
    reponse          TEXT NOT NULL,
    correct          BOOLEAN NOT NULL,
    statut_execution TEXT NOT NULL CHECK (statut_execution IN ('ok','echec_test','erreur','timeout')),
    niveau_aide_vu   TEXT CHECK (niveau_aide_vu IN ('aucune','rappel','indice','explication','correction'))
);
CREATE INDEX IF NOT EXISTS interaction_apprenant_idx ON interaction (apprenant_id, horodatage);

CREATE TABLE IF NOT EXISTS etat_maitrise (                        -- historique : jamais écrasé, toujours ajouté
    apprenant_id     UUID REFERENCES apprenant,
    competence_id    CHAR(3) REFERENCES competence,
    interaction_id   BIGINT REFERENCES interaction,  -- interaction ayant produit la mise à jour
    p_predite        DOUBLE PRECISION NOT NULL,                  -- p_t calculée AVANT la réponse
    l_posterior      DOUBLE PRECISION NOT NULL,                  -- L_t^+
    l_prior_suivant  DOUBLE PRECISION NOT NULL,                  -- L_{t+1}^-
    modele           TEXT NOT NULL,                  -- 'bkt-v1', 'dkt-v1', ...
    PRIMARY KEY (apprenant_id, competence_id, interaction_id)
    -- + requete_id, config_bkt, verdict, version_correcteur : migration_s8_versions.sql (B3)
);

-- Incident de correction (S8, B2) : soumission dont le verdict ne porte pas sur l'apprenant. Aucune ligne dans
-- interaction ni etat_maitrise : l'estimation BKT n'est pas mise à jour. requete_id n'est pas unique ici : la même
-- requête peut être rejouée (même code) après un incident, chaque tentative ratée est gardée.
CREATE TABLE IF NOT EXISTS incident_correction (
    incident_id        BIGSERIAL PRIMARY KEY,
    requete_id         UUID NOT NULL,
    apprenant_id       UUID NOT NULL REFERENCES apprenant,
    exercice_id        TEXT NOT NULL REFERENCES exercice,
    horodatage         TIMESTAMPTZ NOT NULL DEFAULT now(),
    reponse            TEXT NOT NULL,
    verdict            TEXT NOT NULL CHECK (verdict IN ('erreur_correcteur','incident_technique')),
    detail             TEXT NOT NULL,                -- cause attribuée ; jamais renvoyée par l'API
    version_correcteur TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS incident_requete_idx ON incident_correction (requete_id);

CREATE TABLE IF NOT EXISTS recommandation (
    recommandation_id BIGSERIAL PRIMARY KEY,
    apprenant_id     UUID NOT NULL REFERENCES apprenant,
    exercice_id      TEXT NOT NULL REFERENCES exercice,
    politique        TEXT NOT NULL CHECK (politique IN ('P0','P1','P2')),
    score            DOUBLE PRECISION NOT NULL,
    justification    JSONB NOT NULL,                 -- maîtrise, prérequis, difficulté, diversité
    cree_le          TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Émission idempotente d'une recommandation (S8, B3) : POST /recommandations. La réponse envoyée est gardée telle
-- quelle et renvoyée si la même émission revient ; demande sert à refuser un identifiant réutilisé pour autre chose.
CREATE TABLE IF NOT EXISTS emission_recommandation (
    emission_id       UUID PRIMARY KEY,
    apprenant_id      UUID NOT NULL REFERENCES apprenant,
    recommandation_id BIGINT REFERENCES recommandation,   -- NULL si aucun exercice recommandé (termine, ...)
    demande           JSONB NOT NULL,                      -- {apprenant_id, politique, objectif}
    reponse           JSONB NOT NULL,                      -- corps de la réponse envoyée
    cree_le           TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS reponse_rag (
    reponse_id       BIGSERIAL PRIMARY KEY,
    apprenant_id     UUID REFERENCES apprenant,
    question         TEXT NOT NULL,
    niveau_aide      TEXT NOT NULL CHECK (niveau_aide IN ('rappel','indice','explication','correction')),
    reponse          TEXT NOT NULL,
    citations        JSONB NOT NULL,                 -- [{document, version, passage_id}]
    abstention       BOOLEAN NOT NULL,               -- vrai si le corpus ne permet pas de répondre
    modele_llm       TEXT NOT NULL,
    cree_le          TIMESTAMPTZ NOT NULL DEFAULT now()
);
