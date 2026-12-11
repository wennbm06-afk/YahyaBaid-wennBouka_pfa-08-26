/**
 * Pseudonyme de l'apprenant : validation et conservation dans le navigateur (localStorage).
 *
 * Rôle : seul module qui lit ou écrit le pseudonyme. Aucune donnée personnelle : on ne demande qu'un
 * identifiant libre, validé par MOTIF_PSEUDONYME (config.ts). Jalon : étape 4 (journal du 11/12/2026).
 */
import { useCallback, useState } from "react";

import { CLE_STOCKAGE_PSEUDONYME, MOTIF_PSEUDONYME } from "../config";

/** Vrai si le texte est un pseudonyme acceptable (3 à 32 caractères : lettres, chiffres, - et _). */
export function pseudonymeValide(texte: string): boolean {
  return MOTIF_PSEUDONYME.test(texte);
}

/** Lit le pseudonyme gardé, ou null s'il n'y en a pas (ou s'il n'est plus valide). */
function lirePseudonyme(): string | null {
  const valeur = window.localStorage.getItem(CLE_STOCKAGE_PSEUDONYME);
  return valeur && pseudonymeValide(valeur) ? valeur : null;
}

/**
 * Hook : pseudonyme courant et fonctions pour le définir ou l'oublier.
 * @returns [pseudonyme ou null, definir(texte), oublier()] ; definir ignore un texte invalide.
 */
export function usePseudonyme(): [string | null, (texte: string) => boolean, () => void] {
  const [pseudonyme, setPseudonyme] = useState<string | null>(lirePseudonyme);

  const definir = useCallback((texte: string): boolean => {
    if (!pseudonymeValide(texte)) return false;
    window.localStorage.setItem(CLE_STOCKAGE_PSEUDONYME, texte);
    setPseudonyme(texte);
    return true;
  }, []);

  const oublier = useCallback((): void => {
    window.localStorage.removeItem(CLE_STOCKAGE_PSEUDONYME);
    setPseudonyme(null);
  }, []);

  return [pseudonyme, definir, oublier];
}
