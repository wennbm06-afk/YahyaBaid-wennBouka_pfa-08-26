/**
 * Textes de l'écran d'exercice (MOBILE-2, 24/12/2026) : sortis des composants web où ils étaient écrits (Exercice,
 * EnonceExercice, PosteTravail, ResultatSoumission, IncidentSoumission, ContexteExercice, PrerequisProposes,
 * BandeauObjectif, ObjectifAtteint, CarteJustification), mot pour mot, pour être partagés avec l'application mobile.
 * Formulations prudentes : « connaissance estimée » (estimation BKT), « déclarée maîtrisée » (décision du tuteur).
 * Variables : {c} compétence, {o} objectif, {i} identifiant d'exercice, {n} numéro, {h} heure, {s} seuil,
 * {t} statut lisible.
 */

export const CHARGEMENT_EXERCICE = "Le tuteur choisit votre prochain défi…";

// ---------- énoncé
export const LIBELLE_EXERCICE = "Exercice {i}";
export const PREFIXE_MOBILISE = "Mobilise aussi : ";
/** {n} : niveau ; {m} : maximum. */
export const LIBELLE_DIFFICULTE = "Difficulté {n} sur {m}";

// ---------- poste de travail
export const NOM_FICHIER = "solution.py";
export const NOTE_EDITEUR = "Python 3 · tabulation = 4 espaces";
export const NOTE_BAC_A_SABLE = "Votre code est exécuté et testé sur le serveur, dans un bac à sable.";
export const BOUTON_SOUMETTRE = "Soumettre";
export const BOUTON_SOUMISSION_EN_COURS = "Correction en cours…";
export const BOUTON_EXERCICE_SUIVANT = "Exercice suivant";
export const BOUTON_REVENIR_OBJECTIF = "Revenir à l'objectif";

// ---------- résultat jugé
export const TITRE_REUSSI = "Réussi !";
export const TITRE_PAS_ENCORE = "Pas encore";
export const CONSEIL_ECHEC = " Relisez l'énoncé, corrigez, et soumettez à nouveau.";
export const LIBELLE_CONNAISSANCE = "Connaissance estimée de {c}";
export const LIBELLE_PREVISION = "Probabilité de réussite prévue avant cette réponse";
export const LIBELLE_ESTIMATION_APRES = "Connaissance estimée après cette réponse (modèle BKT)";
export const LIBELLE_DECISION = "Décision du tuteur (seuil de décision {s})";
export const DECISION_OUI = "déclarée maîtrisée";
export const DECISION_NON = "pas encore déclarée maîtrisée";
export const NOTE_TEMPS_DEPASSE = "Le code a dépassé le temps autorisé : vérifiez qu'aucune boucle ne tourne sans fin.";

// ---------- incident (B2)
export const TITRE_NON_JUGEE = "Réponse non jugée";
export const TEXTE_INCIDENT =
  "{t} (incident n° {n}, {h}). Cette soumission n'est comptée ni comme réussie ni comme ratée : la connaissance estimée ne change pas.";
export const NOTE_ERREUR_CORRECTEUR = "Le défaut vient de l'exercice, pas de votre réponse.";
export const BOUTON_RENVOYER = "Renvoyer la même réponse";

// ---------- objectif et détour (13/12/2026)
export const BANDEAU_TUTEUR = "Le tuteur choisit pour vous";
export const BANDEAU_TUTEUR_NOTE = "Vous préférez travailler une compétence précise ?";
export const BANDEAU_CHOISIR = "Choisir sur la carte";
export const BANDEAU_OBJECTIF = "Votre objectif";
export const BANDEAU_CHANGER = "Changer";
export const BOUTON_LAISSER_TUTEUR = "Laisser le tuteur choisir";
export const TITRE_DETOUR = "Détour par un prérequis";
export const TEXTE_DETOUR_DEBUT = "Vous consolidez ";
/** {o} : objectif (identifiant et nom). */
export const TEXTE_DETOUR_FIN = ", sur le chemin de votre objectif {o}.";
export const TITRE_PREREQUIS = "Consolider d'abord ?";
/** {o} : identifiant de l'objectif. */
export const TEXTE_PREREQUIS =
  "{o} s'appuie sur ces bases, encore fragiles. Le tuteur vous les propose ; libre à vous d'y faire un détour ou d'aller droit à l'objectif.";
export const PREREQUIS_DIRECT = "prérequis direct";
export const PREREQUIS_AMONT = "plus en amont";
export const BOUTON_FAIRE_EXERCICE = "Faire cet exercice";
export const TITRE_OBJECTIF_ATTEINT = "Objectif atteint";
export const TEXTE_OBJECTIF_ATTEINT = " est maîtrisée selon le tuteur. Bravo ! Quelle est la suite ?";
export const BOUTON_NOUVEL_OBJECTIF = "Choisir un nouvel objectif";

// ---------- « Pourquoi cet exercice ? » : statuts sans exercice, et détail du calcul (CarteJustification)
export const TITRE_RECOMMANDATION = "Recommandation";
export const STATUT_TERMINE = "Le tuteur déclare maîtrisées toutes les compétences du noyau : le parcours est terminé. Bravo !";
/** {o} : identifiant de l'objectif. */
export const STATUT_OBJECTIF_ATTEINT =
  "Le tuteur déclare votre objectif {o} maîtrisé. Choisissez-en un autre sur la carte, ou laissez le tuteur choisir.";
export const STATUT_AUCUN_CANDIDAT =
  "Aucun exercice n'est accessible pour le moment : la banque d'exercices est encore en cours de constitution.";
export const PREFIXE_POLITIQUE = "politique";
export const DETAIL_COMPETENCE = "Compétence travaillée : ";
export const DETAIL_CONNAISSANCE = " — connaissance estimée ";
export const DETAIL_DIFFICULTE = "Difficulté ";
/** {d} : difficulté visée. */
export const DETAIL_DIFFICULTE_CIBLE = " (difficulté visée pour ce niveau estimé : {d})";
export const DETAIL_PREREQUIS = "Prérequis : ";
export const DETAIL_BESOIN = "Besoin (1 − connaissance estimée) : ";
/** {n} : nombre d'exercices accessibles. */
export const DETAIL_HASARD = "Tirage au hasard parmi {n} exercices accessibles";
export const FACTEURS = {
  besoin: { nom: "besoin", explication: "ce qu'il reste à apprendre" },
  preparation: { nom: "préparation", explication: "prérequis acquis" },
  diversite: { nom: "diversité", explication: "varier après des échecs" },
  score: { nom: "score", objectif: "pour votre objectif", sansObjectif: "le plus élevé l'emporte" },
} as const;
