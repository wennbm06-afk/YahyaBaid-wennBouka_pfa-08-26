/**
 * Pictogrammes de la vitrine et de l'accueil (VITRINE-1, 23/12/2026) : traits SVG en ligne, sans fichier image,
 * dans la couleur du texte (currentColor). Décoratifs : masqués aux lecteurs d'écran.
 * MOBILE-2 (24/12/2026) : les tracés sont des données partagées avec l'application mobile (icones/traces.ts).
 */
import { type NomIcone, TRACES } from "../icones/traces";

export type { NomIcone };

/** Pictogramme nommé, de la taille donnée en pixels. */
export function IconeVitrine({ nom, taille = 24 }: { nom: NomIcone; taille?: number }) {
  const trace = TRACES[nom];
  return (
    <svg viewBox="0 0 24 24" width={taille} height={taille} aria-hidden="true" fill="none" stroke="currentColor"
         strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      {trace.chemins.map((d) => <path key={d} d={d} />)}
      {trace.cercles?.map((c) => <circle key={`${c.cx}-${c.cy}`} cx={c.cx} cy={c.cy} r={c.r} />)}
    </svg>
  );
}
