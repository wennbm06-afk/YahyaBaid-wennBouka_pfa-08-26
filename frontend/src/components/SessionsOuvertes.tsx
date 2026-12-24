/**
 * Appareils connectés, page Profil (SESSIONS-1, 23/12/2026) : remplace le seul bouton « Se déconnecter partout ».
 *
 * Lit GET /moi/sessions : la session de ce navigateur en premier (marquée « cet appareil »), puis les autres, avec
 * l'appareil, la dernière activité et la date de connexion. Une autre session se ferme d'un clic (l'appareil devra se
 * reconnecter) ; « Fermer les autres sessions » garde celle-ci ; « Tout fermer » ferme aussi celle-ci et ramène à
 * l'accueil. Après chaque action, la liste et le profil (nombre de sessions) sont relus.
 */
import { useState } from "react";

import { deconnecterAutres, deconnecterPartout, fermerSession, lireSessions } from "../api/comptes";
import { dateHeure, ilYa } from "../format";
import { useAppel } from "../hooks/useAppel";
import { useSession } from "../session/session";
import * as T from "../textes/sessions";
import type { SessionVisible } from "../types/sessions";
import { Chargement, MessageErreur } from "./Etat";

/** Icône d'écran ou de téléphone selon le système annoncé (décorative). */
function IconeAppareil({ appareil }: { appareil: string | null }) {
  const mobile = appareil !== null && /Android|iPhone|iPad/.test(appareil);
  return mobile ? (
    <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
      <rect x="7" y="2.5" width="10" height="19" rx="2.5" fill="none" stroke="currentColor" strokeWidth="1.8" />
      <path d="M11 18.5h2" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
    </svg>
  ) : (
    <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
      <rect x="3" y="4" width="18" height="12" rx="2" fill="none" stroke="currentColor" strokeWidth="1.8" />
      <path d="M8 20h8M12 16v4" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
    </svg>
  );
}

interface Props {
  /** Relit le profil (nombre de sessions ouvertes) après une fermeture. */
  surChangement: () => void;
}

export function SessionsOuvertes({ surChangement }: Props) {
  const { fermer } = useSession();
  const { chargement, donnees, erreur, relancer } = useAppel(() => lireSessions(), []);
  const [envoi, setEnvoi] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  async function agir(action: () => Promise<unknown>, succes: string): Promise<void> {
    setEnvoi(true);
    setMessage(null);
    try {
      await action();
      setMessage(succes);
    } catch {
      // session déjà fermée ailleurs (404) : la liste relue dira ce qui reste
    } finally {
      setEnvoi(false);
      relancer();
      surChangement();
    }
  }

  async function toutFermer(): Promise<void> {
    setEnvoi(true);
    try {
      await deconnecterPartout();
    } finally {
      await fermer();
    }
  }

  if (chargement && !donnees) return <Chargement texte={T.CHARGEMENT_SESSIONS} />;
  if (erreur || !donnees) return <MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} />;
  const autres = donnees.filter((s) => !s.actuelle).length;

  const ligne = (s: SessionVisible) => (
    <li key={s.identifiant} className={`session${s.actuelle ? " session--actuelle" : ""}`}>
      <span className="session__icone">
        <IconeAppareil appareil={s.appareil} />
      </span>
      <div className="session__texte">
        <p className="session__appareil">
          {s.appareil ?? T.APPAREIL_INCONNU}
          {s.actuelle && <span className="session__marque">{T.MARQUE_ACTUELLE}</span>}
        </p>
        <p className="note">
          {s.vue_le && `${T.LIGNE_ACTIVITE.replace("{d}", ilYa(s.vue_le))} · `}
          {T.LIGNE_OUVERTE.replace("{d}", dateHeure(s.cree_le))}
        </p>
      </div>
      {s.actuelle ? (
        <button type="button" className="secondaire session__action" onClick={() => void fermer()} disabled={envoi}>
          {T.BOUTON_ME_DECONNECTER}
        </button>
      ) : (
        <button type="button" className="secondaire session__action" disabled={envoi}
                onClick={() => void agir(() => fermerSession(s.identifiant), T.SESSION_FERMEE)}>
          {T.BOUTON_FERMER_SESSION}
        </button>
      )}
    </li>
  );

  return (
    <>
      <p className="note">{T.INTRO_SESSIONS}</p>
      <ul className="sessions">{donnees.map(ligne)}</ul>
      <p className="note">{autres === 0 ? T.AUCUNE_AUTRE : T.AUTRES_SESSIONS.replace("{n}", String(autres))}</p>
      {message && (
        <p className="succes-champ" role="status">
          {message}
        </p>
      )}
      <div className="actions actions--gauche">
        <button type="button" className="secondaire" disabled={envoi || autres === 0}
                onClick={() => void agir(deconnecterAutres, T.AUTRES_FERMEES)}>
          {T.BOUTON_FERMER_AUTRES}
        </button>
        <button type="button" className="lien" disabled={envoi} onClick={() => void toutFermer()}>
          {T.BOUTON_TOUT_FERMER}
        </button>
      </div>
    </>
  );
}
