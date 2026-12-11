/**
 * Composant ResultatSoumission : verdict des tests et nouvelle maîtrise après une soumission.
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */
import { LIBELLES_STATUT, pourcentage } from "../format";
import type { ResultatInteraction } from "../types/api";

interface ProprietesResultatSoumission {
  resultat: ResultatInteraction;
  /** Seuil de maîtrise (GET /competences), pour situer la nouvelle valeur. */
  seuil: number;
}

/**
 * Affiche « réussi » ou « pas encore », le détail du statut d'exécution, et la maîtrise mise à jour
 * (l_prior_suivant : la valeur qui servira pour la prochaine réponse sur cette compétence).
 */
export function ResultatSoumission({ resultat, seuil }: ProprietesResultatSoumission) {
  const m = resultat.maitrise;
  return (
    <section className={`carte resultat ${resultat.correct ? "resultat--ok" : "resultat--ko"}`} aria-live="polite">
      <h3>{resultat.correct ? "Réussi !" : "Pas encore"}</h3>
      <p>{LIBELLES_STATUT[resultat.statut_execution]}.</p>
      <p>
        Maîtrise estimée de {m.competence_id} : <strong>{pourcentage(m.l_prior_suivant)}</strong> (seuil de maîtrise{" "}
        {pourcentage(seuil)}). Probabilité de réussite prévue avant cette réponse : {pourcentage(m.p_predite)}.
      </p>
      {resultat.statut_execution === "timeout" && (
        <p className="note">Le code a dépassé le temps autorisé : vérifiez qu'aucune boucle ne tourne sans fin.</p>
      )}
    </section>
  );
}
