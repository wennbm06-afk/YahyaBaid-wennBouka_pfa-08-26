-- Migration S8, étape B3 (17/12/2026) : version de chaque état de maîtrise.
-- Chaque ligne de etat_maitrise porte désormais ce qui l'a produite : la soumission (requete_id), l'empreinte de
-- la configuration de suivi (config_bkt, ex. « bkt-v1-apriori:1a2b3c4d5e6f »), le verdict de correction et la
-- version du correcteur (pfa08/tuteur/version_etat.py).
-- Ajout seul et idempotent : StockagePostgres.initialiser() l'exécute après schema.sql à chaque initialisation.
-- Les lignes écrites avant cette migration gardent ces colonnes à NULL : aucune valeur n'est reconstituée après coup
-- (la configuration de l'époque n'est pas enregistrée ; la supposer serait inventer).

ALTER TABLE etat_maitrise ADD COLUMN IF NOT EXISTS requete_id         UUID;
ALTER TABLE etat_maitrise ADD COLUMN IF NOT EXISTS config_bkt         TEXT;
ALTER TABLE etat_maitrise ADD COLUMN IF NOT EXISTS verdict            TEXT;
ALTER TABLE etat_maitrise ADD COLUMN IF NOT EXISTS version_correcteur TEXT;

-- Seuls les verdicts pédagogiques produisent un état (B2) ; NULL autorisé pour les lignes d'avant B3.
ALTER TABLE etat_maitrise DROP CONSTRAINT IF EXISTS etat_maitrise_verdict_check;
ALTER TABLE etat_maitrise
    ADD CONSTRAINT etat_maitrise_verdict_check CHECK (verdict IN ('correct', 'incorrect', 'temps_depasse'));
