/**
 * Carte « Objectif atteint » de l'écran d'exercice : l'objectif choisi est déclaré maîtrisé par le tuteur ; choisir
 * un nouvel objectif ou laisser le tuteur choisir. Sortie de pages/Exercice.tsx le 23/12/2026 (DECOUPE-1) ; contenu
 * et rendu inchangés.
 */
import { Link } from "react-router";
import * as E from "../textes/exercice";

interface Props {
  objectif: string;
  nomCompetence: (id: string) => string;
  laisserLeTuteur: () => void;
}

export function ObjectifAtteint({ objectif, nomCompetence, laisserLeTuteur }: Props) {
  return (
    <section className="carte objectif-atteint">
      <h3 className="carte__titre">{E.TITRE_OBJECTIF_ATTEINT}</h3>
      <p>
        <strong>{objectif} · {nomCompetence(objectif)}</strong>{E.TEXTE_OBJECTIF_ATTEINT}
      </p>
      <div className="objectif-atteint__actions">
        <Link className="bouton" to="/progression">
          {E.BOUTON_NOUVEL_OBJECTIF}
        </Link>
        <button type="button" className="secondaire" onClick={laisserLeTuteur}>
          {E.BOUTON_LAISSER_TUTEUR}
        </button>
      </div>
    </section>
  );
}
