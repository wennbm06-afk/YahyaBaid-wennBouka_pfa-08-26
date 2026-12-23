/**
 * Configuration de l'interface apprenant : la seule source des réglages du frontend.
 *
 * L'adresse de l'API vient de l'environnement Vite (.env.development, ou .env.*.local non versionné) ;
 * les autres réglages sont des choix d'interface, regroupés ici pour n'avoir aucune valeur dispersée dans le code.
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */
import type { NiveauAide } from "./types/api";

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

/**
 * Niveau d'aide envoyé avec chaque question (UI-7, 22/12/2026) : l'apprenant ne le choisit plus. « indice » : le
 * seul passage le plus proche, deux paragraphes au plus (configs/rag.yaml) : une réponse courte et centrée sur la
 * question, sans second passage moins pertinent.
 */
export const NIVEAU_AIDE: NiveauAide = "indice";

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

/**
 * Rythme de l'animation des mini-cours (COURS-1, 22/12/2026), en millisecondes à la vitesse 1 : frappe d'un
 * caractère saisi, apparition d'une ligne affichée par Python, lecture d'un mot de la phrase citée, pause en fin
 * d'étape, durée minimale d'une étape et pas de l'horloge du lecteur. Vitesses proposées à l'apprenant.
 */
export const RYTHME_COURS = { caractere: 38, sortie: 320, mot: 230, pause: 1400, minimum: 3000, pas: 50 } as const;
export const VITESSES_COURS: readonly number[] = [1, 1.5, 2];

/**
 * Seuils des phrases de « Pourquoi cet exercice ? » (MOTIV-1, 22/12/2026), sur la connaissance estimée (0 à 1) :
 * sous `decouverte`, notion à découvrir ; sous `presque`, en cours ; au-delà, presque acquise. Un prérequis au-dessus
 * de `presque` compte comme « base acquise ». Choix d'affichage seulement : la recommandation n'en dépend pas.
 */
export const SEUILS_MOTIVATION = { decouverte: 0.3, presque: 0.75 } as const;

/** Clé du stockage local où est gardé le thème choisi, « clair » ou « sombre » (THEME-1). */
export const CLE_STOCKAGE_THEME = "pfa08.theme";

/**
 * Première visite (ACCUEIL-1, 23/12/2026) : clé posée à la première session ouverte dans ce navigateur (l'accueil
 * s'ouvre ensuite sur « Se connecter ») et préfixe, suivi du pseudonyme, de la marque « écran de bienvenue à voir »
 * posée à l'inscription. Voir session/bienvenue.ts.
 */
export const CLE_STOCKAGE_DEJA_VENU = "pfa08.deja-venu";
export const PREFIXE_STOCKAGE_BIENVENUE = "pfa08.bienvenue.";
