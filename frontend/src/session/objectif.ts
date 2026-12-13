/**
 * Objectif de l'apprenant : la compétence qu'il a choisi de travailler, gardée dans le navigateur (localStorage).
 *
 * Rôle : seul module qui lit ou écrit l'objectif. null signifie « le tuteur choisit » (comportement d'origine,
 * politique P2 sur tout le noyau). L'objectif est rangé par pseudonyme (PREFIXE_STOCKAGE_OBJECTIF + pseudonyme).
 * Jalon : objectif choisi par l'apprenant (journal du 13/12/2026).
 */
import { useCallback, useState } from "react";

import { MOTIF_COMPETENCE, PREFIXE_STOCKAGE_OBJECTIF } from "../config";

/** Lit l'objectif gardé pour ce pseudonyme, ou null (aucun, ou valeur qui n'a pas la forme d'une compétence). */
function lireObjectif(pseudonyme: string | null): string | null {
  if (!pseudonyme) return null;
  const valeur = window.localStorage.getItem(PREFIXE_STOCKAGE_OBJECTIF + pseudonyme);
  return valeur && MOTIF_COMPETENCE.test(valeur) ? valeur : null;
}

/**
 * Hook : objectif du pseudonyme courant et fonction pour le choisir.
 * @returns [objectif ou null, choisir(competence ou null)] ; choisir(null) rend la main au tuteur.
 */
export function useObjectif(pseudonyme: string | null): [string | null, (competence: string | null) => void] {
  // L'état retient pour quel pseudonyme il a été lu : si l'apprenant change, on relit le stockage au lieu de
  // montrer l'objectif du précédent.
  const [etat, setEtat] = useState(() => ({ pour: pseudonyme, objectif: lireObjectif(pseudonyme) }));
  const objectif = etat.pour === pseudonyme ? etat.objectif : lireObjectif(pseudonyme);

  const choisir = useCallback(
    (competence: string | null): void => {
      if (!pseudonyme) return;
      const cle = PREFIXE_STOCKAGE_OBJECTIF + pseudonyme;
      if (competence) window.localStorage.setItem(cle, competence);
      else window.localStorage.removeItem(cle);
      setEtat({ pour: pseudonyme, objectif: competence });
    },
    [pseudonyme],
  );

  return [objectif, choisir];
}
