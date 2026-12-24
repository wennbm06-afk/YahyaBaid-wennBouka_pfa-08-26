/**
 * Composant CarteJustification : explique pourquoi le tuteur recommande cet exercice (« note du tuteur »).
 *
 * Affiche les champs de la justification produite par recommendation/politiques.py. Pour P2, le score est
 *   score = besoin × préparation × diversité,  avec besoin = 1 − maîtrise de la compétence,
 *   préparation = produit des maîtrises des prérequis (élevées à 1 / 0,5 / 0,25 selon le type d'arc),
 *   diversité = 0,5 après 3 échecs consécutifs sur la compétence, 1 sinon (configs/recommandation.yaml).
 * Les trois facteurs sont posés côte à côte pour que l'élève voie d'où vient le choix.
 * Avec un objectif choisi par l'apprenant, le score est celui de P2 pour cette compétence (13/12/2026).
 * Jalons : étape 4 (journal du 11/12/2026) ; double arrondi corrigé (étape 5) ; refonte « carnet » (12/12/2026).
 * MOTIV-1 (22/12/2026, demande du binôme) : la note commence par une raison en mots, sans chiffre
 * (justification/motivation.ts) ; les facteurs et la formule restent consultables dans un détail replié.
 */
import type { ReactNode } from "react";

import { decimal, LIBELLES_ARC, pourcentage } from "../format";
import { motivation } from "../justification/motivation";
import { RESUME_DETAIL, TITRE_POURQUOI } from "../textes/motivation";
import * as E from "../textes/exercice";
import type { Recommandation } from "../types/api";

interface ProprietesCarteJustification {
  recommandation: Recommandation;
  /** Nom lisible d'une compétence à partir de son identifiant (C05 -> « Conditions »). */
  nomCompetence: (id: string) => string;
  /**
   * Maîtrises exactes (GET /etat), facultatives. La justification du backend arrondit les maîtrises à
   * 4 décimales (0,62496 -> 0,6250) : affichées en pourcentage entier, elles pouvaient différer d'un point
   * des barres de progression (62 % / 63 %). Quand l'état est connu, la carte affiche donc sa valeur.
   */
  maitrisesExactes?: Record<string, number>;
  /** Contenu ajouté en bas de la note (ex. bouton « Relever le défi »). */
  action?: ReactNode;
  /** Phrase placée sous le titre (ex. « Si vous en faites votre objectif… », POURQUOI-1). */
  preambule?: string;
}

/** Un facteur de la formule P2 : valeur et ce qu'elle mesure. */
function Facteur({ nom, valeur, explication }: { nom: string; valeur: number; explication: string }) {
  return (
    <div className="facteur">
      <span className="facteur__valeur">{decimal(valeur)}</span>
      <span className="facteur__nom">{nom}</span>
      <span className="facteur__explication">{explication}</span>
    </div>
  );
}

/** Note « Pourquoi cet exercice ? » ; n'affiche que les composantes présentes pour la politique utilisée. */
export function CarteJustification({ recommandation, nomCompetence, maitrisesExactes, action, preambule }: ProprietesCarteJustification) {
  const j = recommandation.justification;
  // Valeur exacte de l'état si elle existe ; sinon valeur de la justification (compétence non travaillée : L0).
  const maitriseAffichee = (competence: string, arrondie: number): number => maitrisesExactes?.[competence] ?? arrondie;
  const motif = motivation(recommandation, nomCompetence, maitrisesExactes);

  if (recommandation.statut !== "ok") {
    const messages: Record<Exclude<Recommandation["statut"], "ok">, string> = {
      termine: E.STATUT_TERMINE,
      objectif_atteint: E.STATUT_OBJECTIF_ATTEINT.replace("{o}", recommandation.objectif ?? ""),
      aucun_candidat: E.STATUT_AUCUN_CANDIDAT,
    };
    return (
      <section className="note-tuteur">
        <h3>{E.TITRE_RECOMMANDATION}</h3>
        {preambule && <p className="note-tuteur__preambule">{preambule}</p>}
        <p>{messages[recommandation.statut]}</p>
      </section>
    );
  }
  return (
    <section className="note-tuteur">
      <h3>{TITRE_POURQUOI}</h3>
      {preambule && <p className="note-tuteur__preambule">{preambule}</p>}
      {motif.accroche && <p className="note-tuteur__accroche">{motif.accroche}</p>}
      {motif.phrases.map((phrase) => (
        <p key={phrase} className="note-tuteur__phrase">
          {phrase}
        </p>
      ))}
      <details className="note-tuteur__detail">
        <summary>
          {RESUME_DETAIL} <span className="note-tuteur__politique">{E.PREFIXE_POLITIQUE} {recommandation.politique}</span>
        </summary>
      <ul className="justification">
        {j.competence && (
          <li>
            {E.DETAIL_COMPETENCE}<strong>{j.competence} · {nomCompetence(j.competence)}</strong>
            {j.maitrise !== undefined && <>{E.DETAIL_CONNAISSANCE}{pourcentage(maitriseAffichee(j.competence, j.maitrise))}</>}
          </li>
        )}
        {j.difficulte !== undefined && (
          <li>
            {E.DETAIL_DIFFICULTE}{j.difficulte}
            {j.difficulte_cible !== undefined && E.DETAIL_DIFFICULTE_CIBLE.replace("{d}", String(j.difficulte_cible))}
          </li>
        )}
        {j.prerequis && j.prerequis.length > 0 && (
          <li>
            {E.DETAIL_PREREQUIS}
            {j.prerequis.map((p) => `${p.source} (${LIBELLES_ARC[p.type]}, ${pourcentage(maitriseAffichee(p.source, p.maitrise))})`).join(", ")}
          </li>
        )}
        {j.score === undefined && j.besoin !== undefined && <li>{E.DETAIL_BESOIN}{decimal(j.besoin)}</li>}
        {j.nb_candidats !== undefined && <li>{E.DETAIL_HASARD.replace("{n}", String(j.nb_candidats))}</li>}
      </ul>
      {j.score !== undefined && j.besoin !== undefined && j.preparation !== undefined && j.diversite !== undefined && (
        <div
          className="formule"
          role="group"
          aria-label={`Score = besoin ${decimal(j.besoin)} × préparation ${decimal(j.preparation)} × diversité ${decimal(j.diversite)} = ${decimal(j.score)}`}
        >
          <Facteur nom={E.FACTEURS.besoin.nom} valeur={j.besoin} explication={E.FACTEURS.besoin.explication} />
          <span className="formule__operateur" aria-hidden="true">×</span>
          <Facteur nom={E.FACTEURS.preparation.nom} valeur={j.preparation} explication={E.FACTEURS.preparation.explication} />
          <span className="formule__operateur" aria-hidden="true">×</span>
          <Facteur nom={E.FACTEURS.diversite.nom} valeur={j.diversite} explication={E.FACTEURS.diversite.explication} />
          <span className="formule__operateur" aria-hidden="true">=</span>
          <div className="facteur facteur--score">
            <span className="facteur__valeur">{decimal(j.score)}</span>
            <span className="facteur__nom">{E.FACTEURS.score.nom}</span>
            <span className="facteur__explication">{recommandation.objectif ? E.FACTEURS.score.objectif : E.FACTEURS.score.sansObjectif}</span>
          </div>
        </div>
      )}
      </details>
      {action && <div className="note-tuteur__action">{action}</div>}
    </section>
  );
}
