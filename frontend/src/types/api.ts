/**
 * Types des données échangées avec l'API : miroir de backend/src/pfa08/api/contrats.py.
 *
 * Rôle : décrire exactement ce que le backend envoie et reçoit, pour que TypeScript signale tout écart.
 * À tenir à jour à chaque modification de contrats.py (aucun import du backend : le frontend ne connaît
 * l'API que par HTTP). Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */

/** Politiques de recommandation acceptées (P0, P1, P2 depuis S6 ; R0-R2 refusés par l'API). */
export type NomPolitique = "P0" | "P1" | "P2";

/** Corps de POST /interactions (SoumissionReponse). */
export interface SoumissionReponse {
  apprenant_id: string;
  exercice_id: string;
  /** Code Python de l'apprenant, 20 000 caractères au plus. */
  code: string;
  /** Clé d'idempotence (UUID) : une requête rejouée avec la même clé n'est comptée qu'une fois. */
  requete_id?: string;
}

/** Corps de POST /recommandations (DemandeRecommandation, B3, 17/12/2026) : émission idempotente. */
export interface DemandeRecommandation {
  apprenant_id: string;
  politique?: NomPolitique;
  objectif?: string | null;
  /** Identifiant choisi par le client : la même émission renvoyée rend la même réponse, sans nouvel enregistrement. */
  emission_id: string;
}

/** Mise à jour BKT renvoyée après une soumission (EtatMaitrise). */
export interface EtatMaitrise {
  competence_id: string;
  /** p_t : probabilité de réussite calculée AVANT la réponse. */
  p_predite: number;
  /** L_t^+ : estimation BKT après la réponse. */
  l_posterior: number;
  /** L_{t+1}^- : estimation BKT après transition, utilisée pour la prochaine réponse (« connaissance estimée » affichée). */
  l_prior_suivant: number;
  modele: string;
  /** Empreinte de la configuration de suivi qui a produit l'état (B3, 17/12/2026) ; null avant le versionnement. */
  config_bkt?: string | null;
  /** Version du correcteur qui a jugé la réponse (B3) ; null avant le versionnement. */
  version_correcteur?: string | null;
}

/** Statuts possibles de l'exécution isolée du code (les deux derniers depuis l'étape B2, 16/12/2026). */
export type StatutExecution = "ok" | "echec_test" | "erreur" | "timeout" | "erreur_correcteur" | "incident_technique";

/**
 * Verdict de correction (B2) : les trois premiers portent sur la réponse et mettent l'estimation BKT à jour ;
 * erreur_correcteur et incident_technique sont des incidents, sans mise à jour.
 */
export type Verdict = "correct" | "incorrect" | "temps_depasse" | "erreur_correcteur" | "incident_technique";

/** Incident de correction (IncidentPublic) : la cause détaillée reste côté serveur. */
export interface IncidentPublic {
  incident_id: number;
  /** Date et heure de l'incident (ISO 8601, UTC). */
  horodatage: string;
  /** Vrai si la même requête (même requete_id, même code) peut être renvoyée. */
  rejouable: boolean;
}

/** Réponse de POST /interactions (ResultatInteraction). */
export interface ResultatInteraction {
  /** null pour un incident : rien n'a été compté. */
  interaction_id: number | null;
  /** null si le verdict ne porte pas sur l'apprenant (incident). */
  correct: boolean | null;
  statut_execution: StatutExecution;
  verdict: Verdict;
  /** Mise à jour BKT ; null pour un incident (aucune mise à jour). */
  maitrise: EtatMaitrise | null;
  /** Décision du tuteur après cette réponse (règle du backend, valeurs exactes) ; ajoutée à l'étape B1 (16/12/2026). */
  declaree_maitrisee: boolean;
  /** Présent seulement pour un incident (B2). */
  incident?: IncidentPublic | null;
}

/** Prérequis d'une compétence dans la justification d'une recommandation. */
export interface PrerequisJustification {
  source: string;
  type: TypeArc;
  maitrise: number;
}

/**
 * Justification d'une recommandation (champ libre côté API : dict). Champs produits par
 * recommendation/politiques.py ; les composantes dépendent de la politique (P1 : besoin ;
 * P2 : besoin, preparation, diversite, score ; P0 : nb_candidats).
 */
export interface Justification {
  competence?: string;
  maitrise?: number;
  prerequis?: PrerequisJustification[];
  difficulte_cible?: number;
  difficulte?: number;
  mode_graphe?: string;
  besoin?: number;
  preparation?: number;
  diversite?: number;
  score?: number;
  nb_candidats?: number;
  /** PARCOURS-1 (22/12/2026) : présent quand le tuteur fait finir la compétence commencée. */
  parcours?: AvancementParcours & { competence: string };
}

/** Exercices de la banque réussis (eux ou une variante) sur une compétence, et nombre total (PARCOURS-1). */
export interface AvancementParcours {
  valides: number;
  total: number;
}

/** Prérequis du chemin vers l'objectif que le tuteur propose de consolider, sans l'imposer (PrerequisPropose). */
export interface PrerequisPropose {
  competence: string;
  maitrise: number;
  /** Exercice choisi par le tuteur pour ce prérequis (difficulté adaptée à la maîtrise). */
  exercice_id: string;
  /** Score P2 du prérequis : les plus hauts sont proposés d'abord. */
  score: number;
  /** Vrai pour un prérequis direct de l'objectif ; faux pour un prérequis plus en amont. */
  direct: boolean;
}

/**
 * Réponse de GET /recommandations/{apprenant_id} (Recommandation). Avec ?objectif= (13/12/2026) : exercice de
 * l'objectif, statut "objectif_atteint" s'il est déjà maîtrisé, et prérequis proposés.
 */
export interface Recommandation {
  statut: "ok" | "termine" | "aucun_candidat" | "objectif_atteint";
  politique: NomPolitique;
  exercice_id: string | null;
  score: number | null;
  justification: Justification;
  /** Compétence choisie par l'apprenant, ou null si le tuteur choisit. */
  objectif: string | null;
  prerequis_proposes: PrerequisPropose[];
}

/** Réponse de GET /etat/{apprenant_id} : compétences observées seulement, historique chronologique. */
export interface EtatApprenant {
  apprenant_id: string;
  maitrise: Record<string, number>;
  /** Paires [exercice_id, correct]. */
  historique: [string, boolean][];
  /** Compétences que le tuteur déclare maîtrisées (règle du backend) ; ajoutée à l'étape B1 (16/12/2026). */
  declarees_maitrisees: string[];
  /** Avancement par compétence de la banque (PARCOURS-1, 22/12/2026). */
  avancement: Record<string, AvancementParcours>;
}

/** Types d'arc du graphe de prérequis. */
export type TypeArc = "obligatoire" | "recommandee" | "approfondissement";

/** Prérequis d'une compétence (Prerequis). */
export interface Prerequis {
  source: string;
  type: TypeArc;
  statut: string;
  /** Vrai seulement si l'arc bloque dans le mode du démonstrateur (aucun en état livré). */
  bloquant: boolean;
}

/** Compétence du référentiel (CompetencePublique). */
export interface CompetencePublique {
  id: string;
  nom: string;
  niveau: number;
  noyau: boolean;
  description: string;
  prerequis: Prerequis[];
}

/** Réponse de GET /competences (ReferentielPublic). */
export interface ReferentielPublic {
  seuil_maitrise: number;
  /** L0 : maîtrise supposée d'une compétence jamais travaillée. */
  maitrise_initiale: number;
  competences: CompetencePublique[];
}

/** Exercice tel que l'API le montre : jamais de tests ni de solution (ExercicePublic). */
export interface ExercicePublic {
  id: string;
  competence: string;
  prerequis_mobilises: string[];
  difficulte: number;
  type: string;
  enonce: string;
}

/** Réponse de GET /sante. */
export interface Sante {
  statut: string;
  exercices_charges: number;
  stockage: string;
}

/** Niveaux d'aide acceptés par POST /aide (NiveauAide), du plus léger au plus complet. */
export type NiveauAide = "rappel" | "indice" | "explication" | "correction";

/** Corps de POST /aide (DemandeAide ; RAG-7, 20/12/2026). */
export interface DemandeAide {
  apprenant_id: string;
  question: string;
  niveau_aide: NiveauAide;
  exercice_id?: string | null;
}

/** Passage du corpus cité par une réponse d'aide (Citation). */
export interface Citation {
  document: string;
  version: string;
  /** « fichier#section », par exemple controlflow#4.4. */
  passage_id: string;
}

/** Réponse de POST /aide (ReponseAide) : extraits cités, ou abstention (citations vides). */
export interface ReponseAide {
  reponse: string;
  citations: Citation[];
  abstention: boolean;
}

/** Session ouverte par POST /comptes ou POST /sessions (SessionPublique ; étape UI-2, 22/12/2026). */
export interface SessionPublique {
  /** Forme choisie à l'inscription : c'est l'identifiant d'apprenant à utiliser. */
  pseudonyme: string;
  /** À envoyer dans l'en-tête Authorization: Bearer <jeton>. */
  jeton: string;
  /** Date d'expiration (ISO 8601). */
  expire_le: string;
}

/** Profil du compte connecté (GET /moi, ProfilPublic). */
export interface ProfilPublic {
  pseudonyme: string;
  /** Date de création du compte (ISO 8601). */
  cree_le: string;
  sessions_actives: number;
}

// ---------- mini-cours (COURS-1, 22/12/2026) : miroir de backend/src/pfa08/api/contrats_cours.py

/** Une étape d'un mini-cours : citation du tutoriel (phrase et/ou exemple de code). */
export interface EtapeCours {
  passage_id: string;
  titre_section: string;
  texte: string | null;
  code: string | null;
}

/** GET /cours/{competence} : étapes vides si le tutoriel ne couvre pas la compétence. */
export interface CoursPublic {
  competence_id: string;
  nom: string;
  document: string;
  version: string;
  etapes: EtapeCours[];
}

// ---------- corrections (CORR-1, 22/12/2026) : miroir de backend/src/pfa08/api/contrats_corrections.py

/** POST /corrections : solution de référence (jamais les tests) et exercice similaire pour valider. */
export interface CorrectionPublique {
  exercice_id: string;
  competence_id: string;
  solution: string;
  exercice_similaire: string | null;
}

/** POST /essais : code corrigé sans être enregistré ni compté. */
export interface ResultatEssai {
  correct: boolean | null;
  statut_execution: ResultatInteraction["statut_execution"];
  verdict: Verdict;
  compte: false;
}
