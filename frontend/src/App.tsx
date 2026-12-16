/**
 * Composant App : mise en page commune (en-tête, navigation) et routes des trois écrans.
 *
 * Les écrans « exercice » et « progression » exigent un pseudonyme : sans lui, retour à l'accueil.
 * L'objectif choisi par l'apprenant (ou null : le tuteur choisit) est tenu ici et partagé par les deux écrans.
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression », sans pied de page (12/12/2026) ;
 * objectif choisi par l'apprenant (13/12/2026) ; encart des limites sur tous les écrans (B1, 16/12/2026).
 */
import type { ReactElement } from "react";
import { Link, Navigate, NavLink, Route, Routes } from "react-router";

import { EncartLimites } from "./components/EncartLimites";
import { Logo } from "./components/Logo";
import { Accueil } from "./pages/Accueil";
import { Exercice } from "./pages/Exercice";
import { Progression } from "./pages/Progression";
import { useObjectif } from "./session/objectif";
import { usePseudonyme } from "./session/pseudonyme";

/** Application complète : l'état du pseudonyme est tenu ici et transmis aux écrans. */
export function App() {
  const [pseudonyme, definirPseudonyme, oublierPseudonyme] = usePseudonyme();
  const [objectif, choisirObjectif] = useObjectif(pseudonyme);

  /** Rend l'écran demandé si un pseudonyme est défini, sinon renvoie à l'accueil. */
  const exigerPseudonyme = (ecran: (id: string) => ReactElement) =>
    pseudonyme ? ecran(pseudonyme) : <Navigate to="/" replace />;

  return (
    <div className="page">
      <header className="entete">
        <Link to={pseudonyme ? "/progression" : "/"} className="marque">
          <Logo />
          <span className="marque__nom">Tuteur Python</span>
        </Link>
        {pseudonyme && (
          <nav aria-label="Navigation principale" className="navigation">
            <NavLink to="/exercice">Exercice</NavLink>
            <NavLink to="/progression">Progression</NavLink>
          </nav>
        )}
        {pseudonyme && (
          <div className="profil">
            <span className="profil__avatar" aria-hidden="true">
              {pseudonyme.charAt(0).toUpperCase()}
            </span>
            <span className="pseudonyme">{pseudonyme}</span>
            <button type="button" className="lien" onClick={oublierPseudonyme}>
              Changer
            </button>
          </div>
        )}
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Accueil pseudonyme={pseudonyme} definirPseudonyme={definirPseudonyme} />} />
          {/* key : changer d'apprenant ou d'objectif remet l'écran à zéro (code saisi, résultat, détour). */}
          <Route
            path="/exercice"
            element={exigerPseudonyme((id) => (
              <Exercice key={`${id}:${objectif ?? ""}`} apprenantId={id} objectif={objectif} choisirObjectif={choisirObjectif} />
            ))}
          />
          <Route
            path="/progression"
            element={exigerPseudonyme((id) => <Progression key={id} apprenantId={id} objectif={objectif} choisirObjectif={choisirObjectif} />)}
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
      <EncartLimites />
    </div>
  );
}
