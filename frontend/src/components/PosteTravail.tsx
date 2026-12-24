/**
 * Poste de travail de l'écran d'exercice : éditeur, « Soumettre » et « Exercice suivant ». Sorti de
 * pages/Exercice.tsx le 23/12/2026 (DECOUPE-1) ; contenu et rendu inchangés. « Soumettre » disparaît quand
 * l'exercice n'est plus compté (correction vue, CORR-1).
 */
import { EditeurCode } from "./EditeurCode";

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
        <span className="poste__fichier">solution.py</span>
        <span className="note">Python 3 · tabulation = 4 espaces</span>
      </div>
      <EditeurCode valeur={code} surChangement={surChangement} lectureSeule={envoi} />
      <div className="actions">
        <p className="note actions__aide">Votre code est exécuté et testé sur le serveur, dans un bac à sable.</p>
        {aResultat && (
          <button type="button" className="secondaire" onClick={suivant}>
            {enDetour ? "Revenir à l'objectif" : "Exercice suivant"}
          </button>
        )}
        {!nonCompte && (
          <button type="button" onClick={soumettre} disabled={envoi || code.trim() === ""}>
            {envoi ? "Correction en cours…" : "Soumettre"}
          </button>
        )}
      </div>
    </section>
  );
}
