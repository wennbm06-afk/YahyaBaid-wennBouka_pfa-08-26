/**
 * Composant BandeauObjectif : rappelle qui choisit la compétence travaillée, l'apprenant (objectif) ou le tuteur.
 *
 * Avec un objectif : son nom, un lien pour en changer (carte du carnet) et « Laisser le tuteur choisir ».
 * Sans objectif : une invitation à en choisir un sur la carte. Jalon : objectif choisi (journal du 13/12/2026).
 */
import { Link } from "react-router";
import * as E from "../textes/exercice";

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
        <span className="bandeau-objectif__libelle">{E.BANDEAU_TUTEUR}</span>
        <span className="note">{E.BANDEAU_TUTEUR_NOTE}</span>
        <Link to="/progression" className="bandeau-objectif__lien">
          {E.BANDEAU_CHOISIR}
        </Link>
      </div>
    );
  }
  return (
    <div className="bandeau-objectif">
      <span className="bandeau-objectif__libelle">{E.BANDEAU_OBJECTIF}</span>
      <span className="pastille">{objectif}</span>
      <strong>{nomCompetence(objectif)}</strong>
      <Link to="/progression" className="bandeau-objectif__lien">
        {E.BANDEAU_CHANGER}
      </Link>
      <button type="button" className="lien" onClick={laisserLeTuteur}>
        {E.BOUTON_LAISSER_TUTEUR}
      </button>
    </div>
  );
}
