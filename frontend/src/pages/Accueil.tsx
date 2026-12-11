/**
 * Écran d'accueil : saisie du pseudonyme de l'apprenant (aucune donnée personnelle), puis accès à l'exercice.
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */
import { type FormEvent, useState } from "react";
import { useNavigate } from "react-router";

import { pseudonymeValide } from "../session/pseudonyme";

interface ProprietesAccueil {
  /** Pseudonyme déjà connu (visite précédente), ou null. */
  pseudonyme: string | null;
  /** Enregistre le pseudonyme ; renvoie faux s'il est invalide. */
  definirPseudonyme: (texte: string) => boolean;
}

/** Formulaire de pseudonyme ; une fois validé, conduit à l'exercice recommandé. */
export function Accueil({ pseudonyme, definirPseudonyme }: ProprietesAccueil) {
  const [saisie, setSaisie] = useState(pseudonyme ?? "");
  const [erreur, setErreur] = useState<string | null>(null);
  const naviguer = useNavigate();

  function valider(evenement: FormEvent): void {
    evenement.preventDefault();
    const texte = saisie.trim();
    if (!definirPseudonyme(texte)) {
      setErreur("De 3 à 32 caractères : lettres sans accent, chiffres, « - » ou « _ ».");
      return;
    }
    naviguer("/exercice");
  }

  return (
    <section className="carte accueil">
      <h2>Bienvenue</h2>
      <p>
        Le tuteur vous propose des exercices de Python adaptés à ce que vous maîtrisez déjà, et explique chacun de ses
        choix.
      </p>
      <form onSubmit={valider} noValidate>
        <label htmlFor="pseudonyme">Choisissez un pseudonyme</label>
        <input
          id="pseudonyme"
          value={saisie}
          onChange={(e) => {
            setSaisie(e.target.value);
            setErreur(null);
          }}
          placeholder="ex. renard-42"
          autoComplete="off"
          aria-invalid={erreur !== null || (saisie !== "" && !pseudonymeValide(saisie.trim()))}
          aria-describedby="aide-pseudonyme"
        />
        <p id="aide-pseudonyme" className="note">
          N'utilisez ni votre nom ni votre adresse électronique : le pseudonyme suffit à retrouver votre progression.
        </p>
        {erreur && (
          <p className="erreur-champ" role="alert">
            {erreur}
          </p>
        )}
        <button type="submit">Commencer</button>
      </form>
    </section>
  );
}
