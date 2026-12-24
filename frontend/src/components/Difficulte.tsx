/**
 * Composant Difficulte : niveau de difficulté d'un exercice (1 à 3) en pastilles remplies.
 * Jalon : refonte de l'interface « carnet de progression » (journal du 12/12/2026).
 */
import * as E from "../textes/exercice";

/** Pastilles de difficulté ; le texte lisible reste disponible pour les lecteurs d'écran. */
export function Difficulte({ niveau, maximum = 3 }: { niveau: number; maximum?: number }) {
  return (
    <span className="difficulte" title={E.LIBELLE_DIFFICULTE.replace("{n}", String(niveau)).replace("{m}", String(maximum))}>
      <span className="visuellement-cache">
        Difficulté {niveau} / {maximum}
      </span>
      {Array.from({ length: maximum }, (_, i) => (
        <span key={i} className={`difficulte__point${i < niveau ? " difficulte__point--plein" : ""}`} aria-hidden="true" />
      ))}
    </span>
  );
}
