/**
 * Réglages propres à l'application mobile (MOBILE-2, 24/12/2026), réexportés par config.ts. Les réglages communs
 * restent ceux du web (frontend/src/reglages.ts).
 */

/** Indentation insérée par la touche ⇥ et ajoutée après une ligne finissant par « : » (4 espaces, PEP 8). */
export const INDENTATION = "    ";

/**
 * Touches rapides au-dessus du clavier du téléphone : les signes de Python difficiles à atteindre sur un clavier
 * tactile. « ⇥ » insère INDENTATION ; les autres s'insèrent tels quels.
 */
export const TOUCHES_RAPIDES: readonly string[] = ["⇥", ":", "(", ")", "[", "]", "{", "}", "=", "\"", "'", "_", "#", "<", ">", "+", "-", "*", "/", "%"];

/** Touche rapide de l'indentation. */
export const TOUCHE_INDENTATION = "⇥";
