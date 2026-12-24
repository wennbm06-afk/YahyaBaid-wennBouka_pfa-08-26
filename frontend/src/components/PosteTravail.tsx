/**
 * Poste de travail de l'écran d'exercice : éditeur, « Soumettre » et « Exercice suivant ». Sorti de
 * pages/Exercice.tsx le 23/12/2026 (DECOUPE-1) ; contenu et rendu inchangés. « Soumettre » disparaît quand
 * l'exercice n'est plus compté (correction vue, CORR-1).
 */
import { EditeurCode } from "./EditeurCode";
import * as E from "../textes/exercice";

interface Props {
  code: string;
  surChangement: (code: string) => void;
  envoi: boolean;
  /** Une réponse a été reçue : « Exercice suivant » (ou « Revenir à l'objectif » en détour) apparaît. */
  aResultat: boolean;
  enDetour: boolean;
  /** Correction vue : l'exercice n'est plus compté, pas de « Soumettre ». */
  nonCompte: boolean;
  soumettre: () => void;
  suivant: () => void;
}

export function PosteTravail({ code, surChangement, envoi, aResultat, enDetour, nonCompte, soumettre, suivant }: Props) {
  return (
    <section className="carte poste">
      <div className="poste__onglet">
        <span className="poste__fichier">{E.NOM_FICHIER}</span>
        <span className="note">{E.NOTE_EDITEUR}</span>
      </div>
      <EditeurCode valeur={code} surChangement={surChangement} lectureSeule={envoi} />
      <div className="actions">
        <p className="note actions__aide">{E.NOTE_BAC_A_SABLE}</p>
        {aResultat && (
          <button type="button" className="secondaire" onClick={suivant}>
            {enDetour ? E.BOUTON_REVENIR_OBJECTIF : E.BOUTON_EXERCICE_SUIVANT}
          </button>
        )}
        {!nonCompte && (
          <button type="button" onClick={soumettre} disabled={envoi || code.trim() === ""}>
            {envoi ? E.BOUTON_SOUMISSION_EN_COURS : E.BOUTON_SOUMETTRE}
          </button>
        )}
      </div>
    </section>
  );
}
