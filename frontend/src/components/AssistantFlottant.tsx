/**
 * Assistant flottant (étape UI-4, 22/12/2026) : un bouton toujours visible ouvre l'aide pédagogique dans un tiroir,
 * sur tous les écrans, au lieu d'un panneau fixe dans la colonne de l'exercice.
 *
 * * Ouvert puis non épinglé : le tiroir se referme avec Échap, le bouton de fermeture, un changement d'écran, ou
 *   un clic ailleurs dans la page (ASSIST-1, 23/12/2026, demande du binôme).
 * * Épinglé : il reste ouvert à côté du travail, d'un écran à l'autre ; le choix est gardé dans le navigateur
 *   (CLE_STOCKAGE_ASSISTANT_EPINGLE). Sur un écran étroit, il recouvre la page (pas de place pour deux colonnes).
 * * Raccourci clavier : Alt + A ouvre ou ferme l'assistant.
 * L'exercice ouvert (session/exerciceCourant.tsx) est joint aux questions ; ailleurs, la question est générale.
 * Le contenu (question, réponse citée) est celui de PanneauAide ; il est gardé quand on referme le tiroir, quelle
 * qu'en soit la façon.
 */
import { useCallback, useEffect, useRef, useState } from "react";
import { useLocation } from "react-router";

import { CLE_STOCKAGE_ASSISTANT_EPINGLE } from "../config";
import { useExerciceCourant } from "../session/exerciceCourant";
import {
  BOUTON_DETACHER,
  BOUTON_EPINGLER,
  BOUTON_FERMER_ASSISTANT,
  BOUTON_OUVRIR_ASSISTANT,
  CONTEXTE_AUCUN,
  CONTEXTE_EXERCICE,
  INFOBULLE_DETACHER,
  INFOBULLE_EPINGLER,
  INFOBULLE_OUVRIR_ASSISTANT,
  TITRE_AIDE,
} from "../textes/aide";
import { PanneauAide } from "./PanneauAide";

function lireEpingle(): boolean {
  return window.localStorage.getItem(CLE_STOCKAGE_ASSISTANT_EPINGLE) === "oui";
}

/** Icône de bulle de discussion (décorative). */
function IconeBulle() {
  return (
    <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
      <path d="M4 5h16v10H9l-5 4z" fill="none" stroke="currentColor" strokeWidth="2" strokeLinejoin="round" />
      <path d="M8 9h8M8 12h5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

/** Icône de punaise (décorative). */
function IconePunaise() {
  return (
    <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
      <path d="M9 3h6l-1 6 3 3H7l3-3zM12 12v9" fill="none" stroke="currentColor" strokeWidth="2" strokeLinejoin="round" strokeLinecap="round" />
    </svg>
  );
}

export function AssistantFlottant({ apprenantId }: { apprenantId: string }) {
  const [epingle, setEpingle] = useState(lireEpingle);
  const [ouvert, setOuvert] = useState(epingle);
  const exerciceId = useExerciceCourant();
  const { pathname } = useLocation();
  const bouton = useRef<HTMLButtonElement>(null);
  const tiroir = useRef<HTMLElement>(null);

  const fermer = useCallback(() => {
    setOuvert(false);
    bouton.current?.focus();
  }, []);

  function basculerEpingle(): void {
    const valeur = !epingle;
    setEpingle(valeur);
    window.localStorage.setItem(CLE_STOCKAGE_ASSISTANT_EPINGLE, valeur ? "oui" : "non");
  }

  // Non épinglé : un changement d'écran referme le tiroir.
  useEffect(() => {
    if (!epingle) setOuvert(false);
    // Dépendance volontairement réduite à pathname : seul un changement d'écran doit refermer le tiroir.
  }, [pathname]);

  // Non épinglé : un clic hors du tiroir le referme, sans reprendre le focus (il va là où l'on a cliqué). Phase de
  // capture : le clic est vu même si un composant de la page (l'éditeur, par exemple) arrête sa propagation.
  useEffect(() => {
    if (!ouvert || epingle) return;
    function surClic(e: PointerEvent): void {
      if (tiroir.current && !tiroir.current.contains(e.target as Node)) setOuvert(false);
    }
    document.addEventListener("pointerdown", surClic, true);
    return () => document.removeEventListener("pointerdown", surClic, true);
  }, [ouvert, epingle]);

  // Échap referme (si non épinglé) ; Alt + A ouvre ou ferme, partout.
  useEffect(() => {
    function surTouche(e: KeyboardEvent): void {
      if (e.altKey && e.key.toLowerCase() === "a") {
        e.preventDefault();
        setOuvert((o) => !o);
      } else if (e.key === "Escape" && ouvert && !epingle) {
        fermer();
      }
    }
    window.addEventListener("keydown", surTouche);
    return () => window.removeEventListener("keydown", surTouche);
  }, [ouvert, epingle, fermer]);

  // À l'ouverture, le champ de question reçoit le focus.
  useEffect(() => {
    if (ouvert) tiroir.current?.querySelector<HTMLTextAreaElement>("textarea")?.focus();
  }, [ouvert]);

  // Épinglé et ouvert : la page laisse la place au tiroir (classe sur <body>, styles/assistant.css).
  useEffect(() => {
    document.body.classList.toggle("assistant-epingle", ouvert && epingle);
    return () => document.body.classList.remove("assistant-epingle");
  }, [ouvert, epingle]);

  return (
    <>
      {!ouvert && (
        <button
          ref={bouton}
          type="button"
          className="assistant__bouton"
          onClick={() => setOuvert(true)}
          title={INFOBULLE_OUVRIR_ASSISTANT}
          aria-expanded={false}
          aria-controls="assistant-tiroir"
        >
          <IconeBulle />
          <span>{BOUTON_OUVRIR_ASSISTANT}</span>
        </button>
      )}
      <aside
        ref={tiroir}
        id="assistant-tiroir"
        className={`assistant__tiroir${ouvert ? " assistant__tiroir--ouvert" : ""}${epingle ? " assistant__tiroir--epingle" : ""}`}
        aria-label={TITRE_AIDE}
        hidden={!ouvert}
      >
        <header className="assistant__entete">
          <h2 className="assistant__titre">
            <IconeBulle /> {TITRE_AIDE}
          </h2>
          <div className="assistant__commandes">
            <button
              type="button"
              className={`assistant__commande${epingle ? " assistant__commande--active" : ""}`}
              onClick={basculerEpingle}
              aria-pressed={epingle}
              title={epingle ? INFOBULLE_DETACHER : INFOBULLE_EPINGLER}
            >
              <IconePunaise /> {epingle ? BOUTON_DETACHER : BOUTON_EPINGLER}
            </button>
            <button type="button" className="assistant__commande" onClick={fermer} aria-label={BOUTON_FERMER_ASSISTANT} title={BOUTON_FERMER_ASSISTANT}>
              ✕
            </button>
          </div>
        </header>
        <p className="assistant__contexte">
          {exerciceId ? (
            <>
              {CONTEXTE_EXERCICE} <strong>{exerciceId}</strong>.
            </>
          ) : (
            CONTEXTE_AUCUN
          )}
        </p>
        <div className="assistant__corps">
          {/* Monté une seule fois : question et réponse restent quand on referme puis rouvre le tiroir. */}
          <PanneauAide apprenantId={apprenantId} exerciceId={exerciceId} integre />
        </div>
      </aside>
    </>
  );
}
