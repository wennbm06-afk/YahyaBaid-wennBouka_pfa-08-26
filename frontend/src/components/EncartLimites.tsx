/**
 * Composant EncartLimites : les limites du démonstrateur, sur tous les écrans de travail (étape B1 de S8, 16/12/2026 ;
 * retiré de la page de connexion le 22/12/2026, UI-6).
 *
 * Toujours visible : un titre et une phrase. Le détail se déplie (élément natif details/summary : accessible
 * au clavier sans code). Textes dans textes/limites.ts.
 */
import { POINTS_LIMITES, RESUME_LIMITES, TITRE_LIMITES } from "../textes/limites";

/** Encart des limites, placé sous le contenu de chaque écran. */
export function EncartLimites() {
  return (
    <aside className="limites" aria-label={TITRE_LIMITES}>
      <details>
        <summary>
          <strong>{TITRE_LIMITES}.</strong> {RESUME_LIMITES} <span className="limites__plus">En savoir plus</span>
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
