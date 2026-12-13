/**
 * Composant ResultatSoumission : verdict des tests et évolution de la maîtrise après une soumission.
 *
 * La barre part de la maîtrise d'avant la réponse et glisse jusqu'à la nouvelle (l_prior_suivant : la valeur
 * qui servira à la prochaine réponse sur cette compétence), pour rendre visible l'effet de la mise à jour BKT.
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression » (12/12/2026).
 */
import { useEffect, useState } from "react";

import { LIBELLES_STATUT, pourcentage } from "../format";
import type { ResultatInteraction } from "../types/api";

interface ProprietesResultatSoumission {
  resultat: ResultatInteraction;
  /** Maîtrise de la compétence juste avant cette réponse (0 à 1). */
  maitriseAvant: number;
  /** Seuil de maîtrise (GET /competences), marqué sur la barre. */
  seuil: number;
  /** Nom lisible de la compétence travaillée. */
  nomCompetence: string;
}

/** Bandeau « Réussi ! » ou « Pas encore », avec la maîtrise avant -> après. */
export function ResultatSoumission({ resultat, maitriseAvant, seuil, nomCompetence }: ProprietesResultatSoumission) {
  const m = resultat.maitrise;
  const apres = m.l_prior_suivant;
  // Largeur affichée : d'abord la valeur d'avant, puis la nouvelle au rendu suivant, ce qui déclenche la
  // transition CSS de la barre.
  const [largeur, setLargeur] = useState(maitriseAvant);
  useEffect(() => {
    const minuterie = window.setTimeout(() => setLargeur(apres), 60);
    return () => window.clearTimeout(minuterie);
  }, [apres]);

  const hausse = apres >= maitriseAvant;
  return (
    <section className={`resultat ${resultat.correct ? "resultat--ok" : "resultat--ko"}`} aria-live="polite">
      <div className="resultat__icone" aria-hidden="true">
        {resultat.correct ? "✓" : "↻"}
      </div>
      <div className="resultat__corps">
        <h3>{resultat.correct ? "Réussi !" : "Pas encore"}</h3>
        <p>
          {LIBELLES_STATUT[resultat.statut_execution]}.
          {!resultat.correct && " Relisez l'énoncé, corrigez, et soumettez à nouveau."}
        </p>
        <div className="evolution">
          <div className="evolution__libelle">
            <span>
              Maîtrise de {m.competence_id} · {nomCompetence}
            </span>
            <span className="evolution__valeurs">
              {pourcentage(maitriseAvant)} <span aria-hidden="true">→</span>
              <span className="visuellement-cache">devient</span> <strong>{pourcentage(apres)}</strong>
            </span>
          </div>
          <div
            className="evolution__piste"
            role="meter"
            aria-label={`Maîtrise estimée de ${m.competence_id}`}
            aria-valuemin={0}
            aria-valuemax={1}
            aria-valuenow={apres}
          >
            <div className={`evolution__remplissage${hausse ? "" : " evolution__remplissage--baisse"}`} style={{ width: `${largeur * 100}%` }} />
            <div className="evolution__seuil" style={{ left: `${seuil * 100}%` }} title={`Seuil de maîtrise ${pourcentage(seuil)}`} />
          </div>
          <p className="note">
            Maîtrise estimée de {m.competence_id} : {pourcentage(apres)} (seuil de maîtrise {pourcentage(seuil)}). Probabilité de
            réussite prévue avant cette réponse : {pourcentage(m.p_predite)}.
          </p>
        </div>
        {resultat.statut_execution === "timeout" && (
          <p className="note">Le code a dépassé le temps autorisé : vérifiez qu'aucune boucle ne tourne sans fin.</p>
        )}
      </div>
    </section>
  );
}
