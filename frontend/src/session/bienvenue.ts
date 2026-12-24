/**
 * Première visite (ACCUEIL-1, puis ACCUEIL-2, 23/12/2026) : ce que le navigateur retient pour accueillir un nouveau venu.
 *
 * Rôle : seul module qui lit ou écrit ces deux marques du stockage local.
 *  - CLE_STOCKAGE_DEJA_VENU : posée à la première session ouverte dans ce navigateur. Sans elle, la vitrine met
 *    « Créer mon compte » en premier, et l'accueil (/) s'ouvre sur « Créer un compte ».
 *  - PREFIXE_STOCKAGE_BIENVENUE + pseudonyme : posée à l'inscription, retirée quand l'accueil de l'apprenant
 *    s'est affiché une fois. Tant qu'elle existe, cet accueil dit « Bienvenue » et ouvre le mode d'emploi.
 * Depuis ACCUEIL-2, toute session ouverte est conduite à l'accueil de l'apprenant (CHEMIN_ACCUEIL), à chaque
 * connexion et pas seulement la première fois.
 * Rien n'est envoyé à l'API : c'est un confort d'affichage, propre au navigateur.
 * Fonctions pures (stockage passé en argument) : testées sans navigateur dans bienvenue.test.ts.
 */
import { CLE_STOCKAGE_DEJA_VENU, PREFIXE_STOCKAGE_BIENVENUE } from "../config";
import type { ModeCompte } from "../components/FormulaireCompte";

/** Ce que ce module utilise du stockage local (window.localStorage dans l'application). */
export interface StockageBienvenue {
  getItem(cle: string): string | null;
  setItem(cle: string, valeur: string): void;
  removeItem(cle: string): void;
}

/** Valeur écrite dans les marques : seule leur présence compte. */
const OUI = "oui";

/** Accueil de l'apprenant connecté : destination de toute session ouverte (ACCUEIL-2). */
export const CHEMIN_ACCUEIL = "/accueil";

/** Onglet ouvert par défaut sur l'accueil : « Créer un compte » si aucune session n'a jamais été ouverte ici. */
export function modeAccueilParDefaut(stockage: StockageBienvenue): ModeCompte {
  return stockage.getItem(CLE_STOCKAGE_DEJA_VENU) === OUI ? "connexion" : "inscription";
}

/**
 * À appeler juste avant d'ouvrir une session : marque le navigateur comme déjà venu et, pour une inscription,
 * met l'écran de bienvenue à voir pour ce pseudonyme.
 */
export function noterSession(stockage: StockageBienvenue, pseudonyme: string, inscription: boolean): void {
  stockage.setItem(CLE_STOCKAGE_DEJA_VENU, OUI);
  if (inscription) stockage.setItem(PREFIXE_STOCKAGE_BIENVENUE + pseudonyme, OUI);
}

/** Vrai si l'écran de bienvenue reste à voir pour ce pseudonyme. */
export function bienvenueAVoir(stockage: StockageBienvenue, pseudonyme: string): boolean {
  return stockage.getItem(PREFIXE_STOCKAGE_BIENVENUE + pseudonyme) === OUI;
}

/** L'écran de bienvenue a été fermé : il ne sera plus montré d'office à ce pseudonyme. */
export function bienvenueVue(stockage: StockageBienvenue, pseudonyme: string): void {
  stockage.removeItem(PREFIXE_STOCKAGE_BIENVENUE + pseudonyme);
}
