/**
 * Carte « Objectif atteint » de l'écran d'exercice : l'objectif choisi est déclaré maîtrisé par le tuteur ; choisir
 * un nouvel objectif ou laisser le tuteur choisir. Sortie de pages/Exercice.tsx le 23/12/2026 (DECOUPE-1) ; contenu
 * et rendu inchangés.
 */
import { Link } from "react-router";

interface Props {
  objectif: string;
  nomCompetence: (id: string) => string;
  laisserLeTuteur: () => void;
}

export function ObjectifAtteint({ objectif, nomCompetence, laisserLeTuteur }: Props) {
  return (
    <section className="carte objectif-atteint">
      <h3 className="carte__titre">Objectif atteint</h3>
      <p>
        <strong>{objectif} · {nomCompetence(objectif)}</strong> est maîtrisée selon le tuteur. Bravo ! Quelle est la suite ?
      </p>
      <div className="objectif-atteint__actions">
        <Link className="bouton" to="/progression">
          Choisir un nouvel objectif
        </Link>
        <button type="button" className="secondaire" onClick={laisserLeTuteur}>
          Laisser le tuteur choisir
        </button>
      </div>
    </section>
  );
}
