/**
 * Formulaire de compte (étape UI-2, 22/12/2026) : deux onglets, « Se connecter » et « Créer un compte ».
 *
 * Les règles de saisie sont vérifiées ici pour guider l'apprenant, puis par l'API, qui seule fait foi (pseudonyme
 * unique à la casse près : 409 ; identifiants faux : 401 ; trop de tentatives : 429). En cas de succès, la session
 * reçue est confiée à session/session.tsx ; App.tsx conduit alors l'apprenant à l'écran de bienvenue (après une
 * inscription) ou à son exercice (ACCUEIL-1, 23/12/2026 : la navigation n'est plus faite ici, elle se croisait avec
 * celle d'App.tsx et menait à la progression).
 * MOBILE-1 (24/12/2026) : contrôle de la saisie et message d'erreur sortis dans session/compte.ts (partagés avec
 * l'application mobile), comportement inchangé.
 */
import { type FormEvent, useState } from "react";

import { connecter, inscrire } from "../api/comptes";
import { noterSession } from "../session/bienvenue";
import { controlerSaisie, messageErreurCompte, type ModeCompte } from "../session/compte";
import { useSession } from "../session/session";
import {
  AIDE_MOT_DE_PASSE,
  AIDE_PSEUDONYME,
  AVERTISSEMENT_RECUPERATION,
  BOUTON_CONNEXION,
  BOUTON_CONNEXION_EN_COURS,
  BOUTON_INSCRIPTION,
  BOUTON_INSCRIPTION_EN_COURS,
  ETIQUETTE_CONFIRMATION,
  ETIQUETTE_MOT_DE_PASSE,
  ETIQUETTE_PSEUDONYME,
  EXEMPLE_PSEUDONYME,
  NOTE_CONFIDENTIALITE,
  ONGLET_CONNEXION,
  ONGLET_INSCRIPTION,
  SESSION_PERDUE,
} from "../textes/compte";
import { ChampMotDePasse } from "./ChampMotDePasse";

export type { ModeCompte };

export function FormulaireCompte({ modeInitial = "connexion" }: { modeInitial?: ModeCompte }) {
  const { ouvrir, perdue } = useSession();
  const [mode, setMode] = useState<ModeCompte>(modeInitial);
  const [pseudonyme, setPseudonyme] = useState("");
  const [motDePasse, setMotDePasse] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [envoi, setEnvoi] = useState(false);
  const [erreur, setErreur] = useState<string | null>(null);
  const inscription = mode === "inscription";

  function changerMode(m: ModeCompte): void {
    setMode(m);
    setErreur(null);
    setConfirmation("");
  }

  async function valider(evenement: FormEvent): Promise<void> {
    evenement.preventDefault();
    const probleme = controlerSaisie(mode, { pseudonyme, motDePasse, confirmation });
    if (probleme) {
      setErreur(probleme);
      return;
    }
    setEnvoi(true);
    setErreur(null);
    try {
      const session = await (inscription ? inscrire : connecter)(pseudonyme.trim(), motDePasse);
      noterSession(window.localStorage, session.pseudonyme, inscription); // lu par App.tsx pour la destination
      ouvrir(session);
    } catch (e) {
      setErreur(messageErreurCompte(e, mode));
    } finally {
      setEnvoi(false);
      setMotDePasse("");
      setConfirmation("");
    }
  }

  return (
    <section className="carte compte" aria-label={inscription ? ONGLET_INSCRIPTION : ONGLET_CONNEXION}>
      <div className="compte__onglets" role="tablist">
        {(["connexion", "inscription"] as const).map((m) => (
          <button key={m} type="button" role="tab" aria-selected={mode === m} className={`compte__onglet${mode === m ? " compte__onglet--actif" : ""}`} onClick={() => changerMode(m)}>
            {m === "connexion" ? ONGLET_CONNEXION : ONGLET_INSCRIPTION}
          </button>
        ))}
      </div>
      {perdue && !erreur && (
        <p className="compte__info" role="status">
          {SESSION_PERDUE}
        </p>
      )}
      <form className="compte__formulaire" onSubmit={valider} noValidate>
        <div className="champ">
          <label htmlFor="compte-pseudonyme">{ETIQUETTE_PSEUDONYME}</label>
          <input
            id="compte-pseudonyme"
            value={pseudonyme}
            onChange={(e) => setPseudonyme(e.target.value)}
            placeholder={EXEMPLE_PSEUDONYME}
            autoComplete="username"
            spellCheck={false}
            disabled={envoi}
            aria-describedby={inscription ? "compte-pseudonyme-aide" : undefined}
          />
          {inscription && (
            <p id="compte-pseudonyme-aide" className="note">
              {AIDE_PSEUDONYME}
            </p>
          )}
        </div>
        <ChampMotDePasse
          id="compte-mot-de-passe"
          etiquette={ETIQUETTE_MOT_DE_PASSE}
          valeur={motDePasse}
          surChangement={setMotDePasse}
          autoComplete={inscription ? "new-password" : "current-password"}
          aide={inscription ? AIDE_MOT_DE_PASSE : undefined}
          desactive={envoi}
        />
        {inscription && (
          <ChampMotDePasse id="compte-confirmation" etiquette={ETIQUETTE_CONFIRMATION} valeur={confirmation} surChangement={setConfirmation} autoComplete="new-password" desactive={envoi} />
        )}
        {inscription && (
          <p className="compte__avertissement" role="note">
            {AVERTISSEMENT_RECUPERATION}
          </p>
        )}
        {erreur && (
          <p className="erreur-champ" role="alert">
            {erreur}
          </p>
        )}
        <button type="submit" disabled={envoi}>
          {envoi ? (inscription ? BOUTON_INSCRIPTION_EN_COURS : BOUTON_CONNEXION_EN_COURS) : inscription ? BOUTON_INSCRIPTION : BOUTON_CONNEXION}
        </button>
      </form>
      <p className="note compte__note">{NOTE_CONFIDENTIALITE}</p>
    </section>
  );
}
