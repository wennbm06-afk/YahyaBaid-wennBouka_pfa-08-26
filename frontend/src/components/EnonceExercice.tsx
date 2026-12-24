/**
 * Énoncé de l'exercice, colonne de gauche de l'écran d'exercice : compétence, difficulté, identifiant, énoncé,
 * prérequis mobilisés et « Revoir le mini-cours ». Sorti de pages/Exercice.tsx le 23/12/2026 (DECOUPE-1), quand la
 * page approchait 300 lignes ; contenu et rendu inchangés.
 */
import { BOUTON_REVOIR } from "../textes/cours";
import type { ExercicePublic } from "../types/api";
import { Difficulte } from "./Difficulte";
import * as E from "../textes/exercice";

interface Props {
  exercice: ExercicePublic;
  nomCompetence: (id: string) => string;
  /** Rouvre le mini-cours de la compétence. */
  revoirCours: () => void;
}

export function EnonceExercice({ exercice, nomCompetence, revoirCours }: Props) {
  return (
    <section className="carte defi">
      <div className="defi__meta">
        <span className="pastille">{exercice.competence}</span>
        <Difficulte niveau={exercice.difficulte} />
      </div>
      <h2 className="defi__titre">{nomCompetence(exercice.competence)}</h2>
      <p className="defi__identifiant">{E.LIBELLE_EXERCICE.replace("{i}", exercice.id)}</p>
      <p className="enonce">{exercice.enonce}</p>
      {exercice.prerequis_mobilises.length > 0 && (
        <p className="note">{E.PREFIXE_MOBILISE}{exercice.prerequis_mobilises.map((id) => `${id} · ${nomCompetence(id)}`).join(", ")}</p>
      )}
      <button type="button" className="secondaire defi__revoir" onClick={revoirCours}>
        {BOUTON_REVOIR}
      </button>
    </section>
  );
}
