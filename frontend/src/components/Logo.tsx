/**
 * Composant Logo : carnet ouvert portant trois compétences reliées, emblème de l'interface.
 * Dessin SVG en ligne (aucun fichier image) ; décoratif, donc masqué aux lecteurs d'écran.
 * Jalon : refonte de l'interface « carnet de progression » (journal du 12/12/2026).
 */

/** Emblème du tuteur, à la taille donnée en pixels. */
export function Logo({ taille = 36 }: { taille?: number }) {
  return (
    <svg className="logo" width={taille} height={taille} viewBox="0 0 40 40" aria-hidden="true">
      <rect x="3" y="5" width="34" height="30" rx="7" className="logo__carnet" />
      <line x1="20" y1="7" x2="20" y2="33" className="logo__reliure" />
      <path d="M11 25 C 14 25, 14 16, 20 16 S 26 22, 29 13" className="logo__trait" />
      <circle cx="11" cy="25" r="3.2" className="logo__point logo__point--1" />
      <circle cx="20" cy="16" r="3.2" className="logo__point logo__point--2" />
      <circle cx="29" cy="13" r="3.2" className="logo__point logo__point--3" />
    </svg>
  );
}
