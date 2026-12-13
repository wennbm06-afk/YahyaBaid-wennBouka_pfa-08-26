/**
 * Composant BandeauObjectif : rappelle qui choisit la compétence travaillée, l'apprenant (objectif) ou le tuteur.
 *
 * Avec un objectif : son nom, un lien pour en changer (carte du carnet) et « Laisser le tuteur choisir ».
 * Sans objectif : une invitation à en choisir un sur la carte. Jalon : objectif choisi (journal du 13/12/2026).
 */
import { Link } from "react-router";

interface ProprietesBandeauObjectif {
  /** Compétence choisie par l'apprenant, ou null si le tuteur choisit. */
  objectif: string | null;
  nomCompetence: (id: string) => string;
  /** Rend la main au tuteur (objectif à null). */
  laisserLeTuteur: () => void;
}

/** Bandeau d'objectif, affiché en tête des écrans exercice et progression. */
export function BandeauObjectif({ objectif, nomCompetence, laisserLeTuteur }: ProprietesBandeauObjectif) {
  if (!objectif) {
    return (
      <div className="bandeau-objectif bandeau-objectif--tuteur">
        <span className="bandeau-objectif__libelle">Le tuteur choisit pour vous</span>
        <span className="note">Vous préférez travailler une compétence précise ?</span>
        <Link to="/progression" className="bandeau-objectif__lien">
          Choisir sur la carte
        </Link>
      </div>
    );
  }
  return (
    <div className="bandeau-objectif">
      <span className="bandeau-objectif__libelle">Votre objectif</span>
      <span className="pastille">{objectif}</span>
      <strong>{nomCompetence(objectif)}</strong>
      <Link to="/progression" className="bandeau-objectif__lien">
        Changer
      </Link>
      <button type="button" className="lien" onClick={laisserLeTuteur}>
        Laisser le tuteur choisir
      </button>
    </div>
  );
}
