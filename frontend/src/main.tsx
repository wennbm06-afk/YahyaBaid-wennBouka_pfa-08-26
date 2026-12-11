/**
 * Point d'entrée de l'interface apprenant : monte l'application React avec le routeur dans #racine.
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router";

import { App } from "./App";
import "./styles.css";

const racine = document.getElementById("racine");
if (!racine) throw new Error("Élément #racine absent de index.html");

createRoot(racine).render(
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
);
