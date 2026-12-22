/**
 * Configuration de l'interface apprenant : la seule source des réglages du frontend.
 *
 * L'adresse de l'API vient de l'environnement Vite (.env.development, ou .env.*.local non versionné) ;
 * les autres réglages sont des choix d'interface, regroupés ici pour n'avoir aucune valeur dispersée dans le code.
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */

/** Lit une variable d'environnement Vite obligatoire ; échoue tôt et clairement si elle manque. */
function lireVariable(nom: string): string {
  const valeur = import.meta.env[nom] as string | undefined;
  if (!valeur) {
    throw new Error(`Variable d'environnement ${nom} absente : voir frontend/.env.example`);
  }
  return valeur.replace(/\/+$/, ""); // sans barre oblique finale, pour concaténer les chemins sans double « // »
}

/** Adresse de l'API du backend (ex. http://127.0.0.1:8000). */
export const URL_API: string = lireVariable("VITE_URL_API");

/**
 * Pseudonyme accepté : 3 à 32 caractères parmi lettres non accentuées, chiffres, « - » et « _ ».
 * Pourquoi si restreint : l'identifiant est stocké en base et apparaît dans les URL ; le limiter décourage la
 * saisie d'un nom réel ou d'une adresse électronique (aucune donnée personnelle, protocole R11).
 */
export const MOTIF_PSEUDONYME = /^[A-Za-z0-9_-]{3,32}$/;

/**
 * Ancienne clé du stockage local (pseudonyme seul, avant les comptes) : effacée au chargement, elle n'ouvre plus
 * aucune session (étape UI-2, 22/12/2026).
 */
export const CLE_STOCKAGE_PSEUDONYME = "pfa08.pseudonyme";

/** Clé du stockage local où la session (pseudonyme, jeton, expiration) est gardée entre deux visites (UI-2). */
export const CLE_STOCKAGE_SESSION = "pfa08.session";

/**
 * Longueur minimale du mot de passe : même valeur que comptes.mot_de_passe_longueur_min de
 * backend/configs/demonstrateur.yaml (l'API refuse en deçà, 422) ; ici, elle guide seulement la saisie.
 */
export const MOT_DE_PASSE_LONGUEUR_MIN = 8;

/** Clé du stockage local où est gardé le choix « assistant épinglé » (UI-4). */
export const CLE_STOCKAGE_ASSISTANT_EPINGLE = "pfa08.assistant.epingle";

/**
 * Préfixe de la clé du stockage local où est gardé l'objectif choisi, suivi du pseudonyme : chaque apprenant
 * qui partage le navigateur garde son propre objectif (journal du 13/12/2026).
 */
export const PREFIXE_STOCKAGE_OBJECTIF = "pfa08.objectif.";

/** Forme d'un identifiant de compétence du référentiel (C01 à C20) : un objectif gardé d'une autre forme est ignoré. */
export const MOTIF_COMPETENCE = /^C\d{2}$/;

/**
 * Longueur maximale d'une question d'aide : même valeur que api.question_longueur_max de backend/configs/rag.yaml
 * (l'API refuse au-delà, 422) ; ici, elle limite seulement la saisie.
 */
export const LONGUEUR_MAX_QUESTION = 1000;

/** Code proposé dans l'éditeur à l'ouverture d'un exercice. */
export const CODE_INITIAL = "# Écrivez votre code Python ici\n";

/**
 * Géométrie de la carte des compétences (écran de progression), en unités du dessin SVG : écart entre deux
 * colonnes (profondeur dans le graphe de prérequis) et entre deux lignes, marge autour, rayon d'un nœud.
 * Le dessin est mis à l'échelle par le navigateur ; ces valeurs fixent seulement ses proportions.
 */
export const GEOMETRIE_CARTE = { pasX: 130, pasY: 112, marge: 62, rayon: 25 } as const;

/** Longueur maximale d'un nom de compétence sous son nœud ; au-delà, coupé (nom complet au survol). */
export const LONGUEUR_ETIQUETTE_CARTE = 16;
