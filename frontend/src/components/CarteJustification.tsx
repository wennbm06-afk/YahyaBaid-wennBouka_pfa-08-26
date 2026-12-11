/**
 * Composant CarteJustification : explique pourquoi le tuteur recommande cet exercice.
 *
 * Affiche les champs de la justification produite par recommendation/politiques.py. Pour P2, le score est
 *   score = besoin × préparation × diversité,  avec besoin = 1 − maîtrise de la compétence,
 *   préparation = produit des maîtrises des prérequis (élevées à 1 / 0,5 / 0,25 selon le type d'arc),
 *   diversité = 0,5 après 3 échecs consécutifs sur la compétence, 1 sinon (configs/recommandation.yaml).
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */
import { decimal, LIBELLES_ARC, pourcentage } from "../format";
import type { Recommandation } from "../types/api";

interface ProprietesCarteJustification {
  recommandation: Recommandation;
  /** Nom lisible d'une compétence à partir de son identifiant (C05 -> « Conditions »). */
  nomCompetence: (id: string) => string;
}

/** Carte « Pourquoi cet exercice ? » ; n'affiche que les composantes présentes pour la politique utilisée. */
export function CarteJustification({ recommandation, nomCompetence }: ProprietesCarteJustification) {
  const j = recommandation.justification;
  if (recommandation.statut !== "ok") {
    return (
      <section className="carte">
        <h3>Recommandation</h3>
        <p>
          {recommandation.statut === "termine"
            ? "Toutes les compétences du noyau sont maîtrisées : le parcours est terminé."
            : "Aucun exercice n'est accessible pour le moment."}
        </p>
      </section>
    );
  }
  return (
    <section className="carte">
      <h3>Pourquoi cet exercice ? (politique {recommandation.politique})</h3>
      <ul className="justification">
        {j.competence && (
          <li>
            Compétence travaillée : <strong>{j.competence} · {nomCompetence(j.competence)}</strong>
            {j.maitrise !== undefined && <> — maîtrise estimée {pourcentage(j.maitrise)}</>}
          </li>
        )}
        {j.difficulte !== undefined && (
          <li>
            Difficulté {j.difficulte}
            {j.difficulte_cible !== undefined && <> (difficulté visée pour ce niveau de maîtrise : {j.difficulte_cible})</>}
          </li>
        )}
        {j.prerequis && j.prerequis.length > 0 && (
          <li>
            Prérequis :{" "}
            {j.prerequis.map((p) => `${p.source} (${LIBELLES_ARC[p.type]}, ${pourcentage(p.maitrise)})`).join(", ")}
          </li>
        )}
        {j.score !== undefined && j.besoin !== undefined && j.preparation !== undefined && j.diversite !== undefined && (
          <li>
            Score = besoin {decimal(j.besoin)} × préparation {decimal(j.preparation)} × diversité {decimal(j.diversite)} ={" "}
            <strong>{decimal(j.score)}</strong>
          </li>
        )}
        {j.score === undefined && j.besoin !== undefined && <li>Besoin (1 − maîtrise) : {decimal(j.besoin)}</li>}
        {j.nb_candidats !== undefined && <li>Tirage au hasard parmi {j.nb_candidats} exercices accessibles</li>}
      </ul>
    </section>
  );
}
