/**
 * Composant App : mise en page commune (en-tête, navigation) et routes des trois écrans.
 *
 * Les écrans « exercice » et « progression » exigent un pseudonyme : sans lui, retour à l'accueil.
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */
import type { ReactElement } from "react";
import { Navigate, NavLink, Route, Routes } from "react-router";

import { Accueil } from "./pages/Accueil";
import { Exercice } from "./pages/Exercice";
import { Progression } from "./pages/Progression";
import { usePseudonyme } from "./session/pseudonyme";

/** Application complète : l'état du pseudonyme est tenu ici et transmis aux écrans. */
export function App() {
  const [pseudonyme, definirPseudonyme, oublierPseudonyme] = usePseudonyme();

  /** Rend l'écran demandé si un pseudonyme est défini, sinon renvoie à l'accueil. */
  const exigerPseudonyme = (ecran: (id: string) => ReactElement) =>
    pseudonyme ? ecran(pseudonyme) : <Navigate to="/" replace />;

  return (
    <div className="page">
      <header className="entete">
        <h1>Tuteur Python</h1>
        {pseudonyme && (
          <nav aria-label="Navigation principale">
            <NavLink to="/exercice">Exercice</NavLink>
            <NavLink to="/progression">Progression</NavLink>
            <span className="pseudonyme">{pseudonyme}</span>
            <button type="button" className="lien" onClick={oublierPseudonyme}>
              Changer de pseudonyme
            </button>
          </nav>
        )}
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Accueil pseudonyme={pseudonyme} definirPseudonyme={definirPseudonyme} />} />
          {/* key : changer d'apprenant remet l'écran à zéro (code saisi, résultat affiché). */}
          <Route path="/exercice" element={exigerPseudonyme((id) => <Exercice key={id} apprenantId={id} />)} />
          <Route path="/progression" element={exigerPseudonyme((id) => <Progression key={id} apprenantId={id} />)} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
      <footer className="pied">PFA 08 · EMSI Casablanca · démonstrateur : les estimations de maîtrise sont indicatives.</footer>
    </div>
  );
}
