/**
 * Composants Chargement et MessageErreur : affichage commun de l'attente et des erreurs d'appel à l'API.
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression » (12/12/2026).
 */

/** Indicateur d'attente accessible (annoncé par les lecteurs d'écran), avec trois points animés. */
export function Chargement({ texte = "Chargement…" }: { texte?: string }) {
  return (
    <div className="chargement" role="status">
      <span className="chargement__points" aria-hidden="true">
        <span />
        <span />
        <span />
      </span>
      {texte}
    </div>
  );
}

/** Message d'erreur avec bouton « Réessayer » si une relance est possible. */
export function MessageErreur({ message, relancer }: { message: string; relancer?: () => void }) {
  return (
    <div className="carte erreur" role="alert">
      <p className="erreur__titre">Le tuteur ne répond pas</p>
      <p>{message}</p>
      {relancer && (
        <button type="button" onClick={relancer}>
          Réessayer
        </button>
      )}
    </div>
  );
}
