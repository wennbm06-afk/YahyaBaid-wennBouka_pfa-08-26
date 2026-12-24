/**
 * Pictogrammes de la vitrine et de l'accueil (VITRINE-1, 23/12/2026) : traits SVG en ligne, sans fichier image,
 * dans la couleur du texte (currentColor). Décoratifs : masqués aux lecteurs d'écran.
 */
import type { ReactElement } from "react";

export type NomIcone = "cours" | "code" | "aide" | "carte" | "historique" | "lune" | "defi" | "etoile" | "conseil";

const TRACES: Record<NomIcone, ReactElement> = {
  cours: <path d="M4 5.5C6.5 4.5 9.5 4.5 12 6c2.5-1.5 5.5-1.5 8-.5v13c-2.5-1-5.5-1-8 .5-2.5-1.5-5.5-1.5-8-.5zM12 6v13.5" />,
  code: <path d="M8.5 8 4.5 12l4 4M15.5 8l4 4-4 4M13.5 5.5l-3 13" />,
  aide: <path d="M4 5h16v10H9l-5 4zM8 9h8M8 12h5" />,
  carte: (
    <>
      <circle cx="6" cy="17" r="2.4" />
      <circle cx="12" cy="7" r="2.4" />
      <circle cx="18" cy="15" r="2.4" />
      <path d="M7.3 15 10.8 9M13.6 8.7l3.2 4.5" />
    </>
  ),
  historique: <path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3M4.5 4.5v3.6h3.6M12 8v4.5l3 2" />,
  lune: <path d="M19 14.5A7.5 7.5 0 0 1 9.5 5a7.5 7.5 0 1 0 9.5 9.5z" />,
  defi: <path d="M6 20V4.5M6 5h11l-2.5 4L17 13H6" />,
  etoile: <path d="m12 4 2.4 5 5.4.6-4 3.7 1.1 5.4L12 16l-4.9 2.7 1.1-5.4-4-3.7 5.4-.6z" />,
  conseil: <path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z" />,
};

/** Pictogramme nommé, de la taille donnée en pixels. */
export function IconeVitrine({ nom, taille = 24 }: { nom: NomIcone; taille?: number }) {
  return (
    <svg viewBox="0 0 24 24" width={taille} height={taille} aria-hidden="true" fill="none" stroke="currentColor"
         strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      {TRACES[nom]}
    </svg>
  );
}
