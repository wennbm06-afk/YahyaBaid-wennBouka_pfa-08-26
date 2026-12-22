/**
 * Composant EncartLimites : les limites du démonstrateur (étape B1 de S8, 16/12/2026). Depuis UI-6 (22/12/2026,
 * demande du binôme), il n'est plus en bas de chaque écran : il est dans la page Profil, sans la mention « En savoir plus ».
 *
 * Toujours visible : un titre et une phrase. Le détail se déplie (élément natif details/summary : accessible
 * au clavier sans code). Textes dans textes/limites.ts.
 */
import { POINTS_LIMITES, RESUME_LIMITES, TITRE_LIMITES } from "../textes/limites";

/** Encart des limites, dans la page Profil ; le détail se déplie au clic sur le titre. */
export function EncartLimites() {
  return (
    <aside className="limites" aria-label={TITRE_LIMITES}>
      <details>
        <summary>
          <strong>{TITRE_LIMITES}.</strong> {RESUME_LIMITES}
        </summary>
        <ul>
          {POINTS_LIMITES.map((point) => (
            <li key={point}>{point}</li>
          ))}
        </ul>
      </details>
    </aside>
  );
}
