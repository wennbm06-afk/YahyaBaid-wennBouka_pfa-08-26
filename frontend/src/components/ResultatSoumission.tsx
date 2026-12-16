/**
 * Composant ResultatSoumission : verdict des tests, puis trois informations DISTINCTES sur la compétence.
 *
 *   1. probabilité de réussite prévue AVANT la réponse (p_predite) : une prévision du modèle, pas un jugement ;
 *   2. connaissance estimée APRÈS la réponse (l_prior_suivant, estimation BKT qui servira à la prochaine réponse) ;
 *   3. décision du tuteur (declaree_maitrisee), calculée par le backend avec sa règle et les valeurs exactes.
 * Les pourcentages sont arrondis à l'affichage seulement ; aucune décision n'est prise ici.
 * La barre part de l'estimation d'avant et glisse jusqu'à la nouvelle, pour rendre visible la mise à jour BKT.
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression » (12/12/2026) ;
 * séparation prévision / estimation / décision (B1, 16/12/2026).
 */
import { useEffect, useState } from "react";

import { LIBELLES_STATUT, pourcentage } from "../format";
import type { EtatMaitrise, ResultatInteraction } from "../types/api";

interface ProprietesResultatSoumission {
  /** Résultat d'un verdict pédagogique : maitrise et correct sont renseignés (les incidents ont leur composant). */
  resultat: ResultatInteraction & { maitrise: EtatMaitrise; correct: boolean };
  /** Connaissance estimée de la compétence juste avant cette réponse (0 à 1). */
  maitriseAvant: number;
  /** Seuil de décision du tuteur (GET /competences), marqué sur la barre. */
  seuil: number;
  /** Nom lisible de la compétence travaillée. */
  nomCompetence: string;
}

/** Bandeau « Réussi ! » ou « Pas encore », estimation avant -> après, puis prévision, estimation et décision. */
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
              Connaissance estimée de {m.competence_id} · {nomCompetence}
            </span>
            <span className="evolution__valeurs">
              {pourcentage(maitriseAvant)} <span aria-hidden="true">→</span>
              <span className="visuellement-cache">devient</span> <strong>{pourcentage(apres)}</strong>
            </span>
          </div>
          <div
            className="evolution__piste"
            role="meter"
            aria-label={`Connaissance estimée de ${m.competence_id}`}
            aria-valuemin={0}
            aria-valuemax={1}
            aria-valuenow={apres}
          >
            <div className={`evolution__remplissage${hausse ? "" : " evolution__remplissage--baisse"}`} style={{ width: `${largeur * 100}%` }} />
            <div className="evolution__seuil" style={{ left: `${seuil * 100}%` }} title={`Seuil de décision ${pourcentage(seuil)}`} />
          </div>
          <dl className="mesures">
            <div>
              <dt>Probabilité de réussite prévue avant cette réponse</dt>
              <dd>{pourcentage(m.p_predite)}</dd>
            </div>
            <div>
              <dt>Connaissance estimée après cette réponse (modèle BKT)</dt>
              <dd>{pourcentage(apres)}</dd>
            </div>
            <div>
              <dt>Décision du tuteur (seuil de décision {pourcentage(seuil)})</dt>
              <dd>{resultat.declaree_maitrisee ? "déclarée maîtrisée" : "pas encore déclarée maîtrisée"}</dd>
            </div>
          </dl>
        </div>
        {resultat.statut_execution === "timeout" && (
          <p className="note">Le code a dépassé le temps autorisé : vérifiez qu'aucune boucle ne tourne sans fin.</p>
        )}
      </div>
    </section>
  );
}
