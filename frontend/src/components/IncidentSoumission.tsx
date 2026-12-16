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
        <h3>Réponse non jugée</h3>
        <p>
          {LIBELLES_STATUT[verdict]} (incident n° {incident.incident_id}, {heure}). Cette soumission n'est comptée ni comme
          réussie ni comme ratée : la connaissance estimée ne change pas.
        </p>
        {verdict === "erreur_correcteur" && <p className="note">Le défaut vient de l'exercice, pas de votre réponse.</p>}
        {incident.rejouable && renvoyer && (
          <button type="button" className="secondaire" onClick={renvoyer} disabled={envoi}>
            {envoi ? "Correction en cours…" : "Renvoyer la même réponse"}
          </button>
        )}
      </div>
    </section>
  );
}
