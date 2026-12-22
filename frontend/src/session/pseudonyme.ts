/**
 * Règle de forme du pseudonyme (MOTIF_PSEUDONYME, config.ts), vérifiée avant l'appel à l'API des comptes.
 *
 * Jalons : étape 4 (journal du 11/12/2026) ; UI-2 (22/12/2026) : le pseudonyme n'est plus gardé seul dans le
 * navigateur (il ouvrait le carnet de n'importe qui) ; la session d'un compte le remplace (session/session.tsx).
 */
import { MOTIF_PSEUDONYME } from "../config";

/** Vrai si le texte est un pseudonyme acceptable (3 à 32 caractères : lettres, chiffres, - et _). */
export function pseudonymeValide(texte: string): boolean {
  return MOTIF_PSEUDONYME.test(texte);
}
