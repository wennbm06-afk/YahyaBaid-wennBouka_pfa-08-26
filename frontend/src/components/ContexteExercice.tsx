/**
 * Composant ContexteExercice : la carte sous l'énoncé, selon la situation (extrait de pages/Exercice.tsx, CORR-1,
 * 22/12/2026, pour garder ce fichier sous 300 lignes ; contenu inchangé, plus le cas « exercice similaire ») :
 *   * exercice similaire après une correction (CORR-1) : il compte pour la progression ;
 *   * détour par un prérequis de l'objectif (13/12/2026) ;
 *   * sinon, « Pourquoi cet exercice ? » (CarteJustification).
 */
import { BOUTON_RETOUR_TUTEUR, TEXTE_SIMILAIRE, TITRE_SIMILAIRE } from "../textes/correction";
import type { PrerequisPropose, Recommandation } from "../types/api";
import { CarteJustification } from "./CarteJustification";
import * as E from "../textes/exercice";

interface ProprietesContexte {
  similaire: boolean;
  detour: PrerequisPropose | null;
  objectif: string | null;
  recommandation: Recommandation;
  nomCompetence: (id: string) => string;
  maitrisesExactes: Record<string, number>;
  /** Retour au choix du tuteur (ou à l'objectif). */
  surRetour: () => void;
}

export function ContexteExercice({ similaire, detour, objectif, recommandation, nomCompetence, maitrisesExactes, surRetour }: ProprietesContexte) {
  return (
    <>
      {similaire ? (
        <section className="carte detour">
          <h3 className="carte__titre">{TITRE_SIMILAIRE}</h3>
          <p>{TEXTE_SIMILAIRE}</p>
          <button type="button" className="secondaire" onClick={surRetour}>
            {BOUTON_RETOUR_TUTEUR}
          </button>
        </section>
      ) : detour && objectif ? (
        <section className="carte detour">
          <h3 className="carte__titre">{E.TITRE_DETOUR}</h3>
          <p>
            {E.TEXTE_DETOUR_DEBUT}
            <strong>{detour.competence} · {nomCompetence(detour.competence)}</strong>
            {E.TEXTE_DETOUR_FIN.replace("{o}", `${objectif} · ${nomCompetence(objectif)}`)}
          </p>
          <button type="button" className="secondaire" onClick={surRetour}>
            {E.BOUTON_REVENIR_OBJECTIF}
          </button>
        </section>
      ) : (
        <CarteJustification recommandation={recommandation} nomCompetence={nomCompetence} maitrisesExactes={maitrisesExactes} />
      )}
    </>
  );
}
