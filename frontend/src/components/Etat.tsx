/**
 * Composants Chargement et MessageErreur : affichage commun de l'attente et des erreurs d'appel à l'API.
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */

/** Indicateur d'attente accessible (annoncé par les lecteurs d'écran). */
export function Chargement({ texte = "Chargement…" }: { texte?: string }) {
  return (
    <p className="chargement" role="status">
      {texte}
    </p>
  );
}

/** Message d'erreur avec bouton « Réessayer » si une relance est possible. */
export function MessageErreur({ message, relancer }: { message: string; relancer?: () => void }) {
  return (
    <div className="carte erreur" role="alert">
      <p>{message}</p>
      {relancer && (
        <button type="button" onClick={relancer}>
          Réessayer
        </button>
      )}
    </div>
  );
}
