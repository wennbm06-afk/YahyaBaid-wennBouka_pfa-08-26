/**
 * Saisie du code sur téléphone (MOBILE-2, 24/12/2026) : fonctions pures, testées dans saisie.test.ts, utilisées par
 * composants/EditeurCode.tsx. Un clavier tactile n'a ni tabulation ni indentation automatique : la touche rapide
 * « ⇥ » insère l'indentation, et un retour à la ligne reprend celle de la ligne précédente (un niveau de plus
 * après « : », comme le ferait un éditeur Python).
 */

/** Texte et position du curseur après une modification. */
export interface Edition {
  texte: string;
  curseur: number;
}

/** Remplace la sélection [debut, fin[ par `ajout` ; le curseur se place après l'ajout. */
export function inserer(texte: string, debut: number, fin: number, ajout: string): Edition {
  const a = Math.max(0, Math.min(debut, texte.length));
  const b = Math.max(a, Math.min(fin, texte.length));
  return { texte: texte.slice(0, a) + ajout + texte.slice(b), curseur: a + ajout.length };
}

/** Espaces en tête de la ligne qui se termine à la position `fin` (exclue). */
function indentationDeLigne(texte: string, fin: number): { indentation: string; ligne: string } {
  const debut = texte.lastIndexOf("\n", fin - 1) + 1;
  const ligne = texte.slice(debut, fin);
  return { indentation: /^[ \t]*/.exec(ligne)?.[0] ?? "", ligne };
}

/**
 * Si `nouveau` est `ancien` avec un seul retour à la ligne tapé, renvoie le texte où la nouvelle ligne reprend
 * l'indentation de la précédente (plus `indentation` si celle-ci finit par « : »). Sinon (collage, effacement,
 * autre caractère, ou rien à ajouter) : null, le texte tapé est gardé tel quel.
 */
export function indenterApresRetour(ancien: string, nouveau: string, indentation: string): Edition | null {
  if (nouveau.length !== ancien.length + 1) return null;
  let i = 0;
  while (i < ancien.length && ancien[i] === nouveau[i]) i += 1;
  if (nouveau[i] !== "\n" || nouveau.slice(i + 1) !== ancien.slice(i)) return null;
  // Dans une suite de retours, on ne sait pas lequel a été tapé : on retient le premier, après la dernière ligne écrite.
  while (i > 0 && nouveau[i - 1] === "\n") i -= 1;
  const { indentation: reprise, ligne } = indentationDeLigne(nouveau, i);
  const ajout = ligne.trimEnd().endsWith(":") ? reprise + indentation : reprise;
  if (ajout === "") return null;
  return inserer(nouveau, i + 1, i + 1, ajout);
}
