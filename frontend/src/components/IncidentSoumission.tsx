/**
 * Composant IncidentSoumission : la correction n'a pas pu juger la réponse (étape B2, 16/12/2026).
 *
 * Deux cas, signalés par le backend : erreur du correcteur (défaut de l'exercice) ou incident technique (cause
 * indéterminée). Dans les deux cas, rien n'est compté : ni réussite, ni échec, ni mise à jour de l'estimation BKT.
 * La même réponse peut être renvoyée telle quelle (même identifiant de requête : rejeu contrôlé par le backend).
 * La cause détaillée reste côté serveur ; seuls le verdict, le numéro et l'heure de l'incident sont affichés.
 */
import { LIBELLES_STATUT } from "../format";
import type { IncidentPublic, Verdict } from "../types/api";
import * as E from "../textes/exercice";

interface ProprietesIncidentSoumission {
  verdict: Extract<Verdict, "erreur_correcteur" | "incident_technique">;
  incident: IncidentPublic;
  /** Renvoie la même réponse, sans modification (absent si le rejeu n'est pas proposé). */
  renvoyer?: () => void;
  /** Vrai pendant l'envoi. */
  envoi: boolean;
}

/** Bandeau neutre : la réponse n'est ni réussie ni ratée, elle n'a pas été jugée. */
export function IncidentSoumission({ verdict, incident, renvoyer, envoi }: ProprietesIncidentSoumission) {
  const heure = new Date(incident.horodatage).toLocaleTimeString("fr-FR");
  return (
    <section className="resultat resultat--incident" aria-live="polite">
      <div className="resultat__icone" aria-hidden="true">
        !
      </div>
      <div className="resultat__corps">
        <h3>{E.TITRE_NON_JUGEE}</h3>
        <p>{E.TEXTE_INCIDENT.replace("{t}", LIBELLES_STATUT[verdict]).replace("{n}", String(incident.incident_id)).replace("{h}", heure)}</p>
        {verdict === "erreur_correcteur" && <p className="note">{E.NOTE_ERREUR_CORRECTEUR}</p>}
        {incident.rejouable && renvoyer && (
          <button type="button" className="secondaire" onClick={renvoyer} disabled={envoi}>
            {envoi ? E.BOUTON_SOUMISSION_EN_COURS : E.BOUTON_RENVOYER}
          </button>
        )}
      </div>
    </section>
  );
}
