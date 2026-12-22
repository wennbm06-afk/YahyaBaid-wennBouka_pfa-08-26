/**
 * Point d'entrée de l'interface apprenant : monte l'application React avec le routeur dans #racine.
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression » : polices et styles (12/12/2026).
 */
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router";

import { App } from "./App";
import { FournisseurExercice } from "./session/exerciceCourant";
import { FournisseurSession } from "./session/session";
// Polices servies par l'application (aucun CDN) : Fraunces pour les titres (axes SOFT et WONK compris), Nunito pour le texte.
import "@fontsource-variable/fraunces/full.css";
import "@fontsource-variable/fraunces/full-italic.css";
import "@fontsource-variable/nunito";
// Styles : thème d'abord (variables), puis éléments communs, écrans et carte.
import "./styles/theme.css";
import "./styles/composants.css";
import "./styles/accueil.css";
import "./styles/exercice.css";
import "./styles/justification.css";
import "./styles/progression.css";
import "./styles/carte.css";
import "./styles/objectif.css";
import "./styles/limites.css";
import "./styles/aide.css";
import "./styles/compte.css";
import "./styles/assistant.css";

const racine = document.getElementById("racine");
if (!racine) throw new Error("Élément #racine absent de index.html");

createRoot(racine).render(
  <StrictMode>
    <BrowserRouter>
      <FournisseurSession>
        <FournisseurExercice>
          <App />
        </FournisseurExercice>
      </FournisseurSession>
    </BrowserRouter>
  </StrictMode>,
);
