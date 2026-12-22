/**
 * Composant App : mise en page commune (en-tête, navigation, assistant) et routes des écrans.
 *
 * Écrans publics : l'accueil (/, connexion), /inscription. Écrans du compte connecté : exercice, progression,
 * profil ; sans session, retour à l'accueil. Une session déjà ouverte qui arrive sur l'accueil est conduite à son
 * carnet. L'objectif choisi par l'apprenant (ou null : le tuteur choisit) est tenu ici et partagé par les écrans.
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression », sans pied de page (12/12/2026) ;
 * objectif choisi par l'apprenant (13/12/2026) ; encart des limites sur tous les écrans (B1, 16/12/2026) ;
 * UI-2 à UI-4 (22/12/2026) : comptes et sessions, écran Profil, assistant flottant épinglable.
 */
import type { ReactElement } from "react";
import { Link, Navigate, NavLink, Route, Routes } from "react-router";

import { AssistantFlottant } from "./components/AssistantFlottant";
import { EncartLimites } from "./components/EncartLimites";
import { Logo } from "./components/Logo";
import { MenuCompte } from "./components/MenuCompte";
import { Accueil } from "./pages/Accueil";
import { Exercice } from "./pages/Exercice";
import { Profil } from "./pages/Profil";
import { Progression } from "./pages/Progression";
import { useObjectif } from "./session/objectif";
import { useSession } from "./session/session";

/** Application complète : la session vient de FournisseurSession (main.tsx). */
export function App() {
  const { session } = useSession();
  const pseudonyme = session?.pseudonyme ?? null;
  const [objectif, choisirObjectif] = useObjectif(pseudonyme);

  /** Rend l'écran demandé si une session est ouverte, sinon renvoie à l'accueil. */
  const exigerSession = (ecran: (id: string) => ReactElement) => (pseudonyme ? ecran(pseudonyme) : <Navigate to="/" replace />);
  /** Écran public : une session ouverte est conduite à son carnet. */
  const publique = (ecran: ReactElement) => (pseudonyme ? <Navigate to="/progression" replace /> : ecran);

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
            <NavLink to="/profil">Profil</NavLink>
          </nav>
        )}
        {pseudonyme && <MenuCompte pseudonyme={pseudonyme} />}
      </header>
      <main>
        <Routes>
          <Route path="/" element={publique(<Accueil />)} />
          <Route path="/inscription" element={publique(<Accueil key="inscription" modeInitial="inscription" />)} />
          {/* key : changer d'apprenant ou d'objectif remet l'écran à zéro (code saisi, résultat, détour). */}
          <Route
            path="/exercice"
            element={exigerSession((id) => (
              <Exercice key={`${id}:${objectif ?? ""}`} apprenantId={id} objectif={objectif} choisirObjectif={choisirObjectif} />
            ))}
          />
          <Route
            path="/progression"
            element={exigerSession((id) => <Progression key={id} apprenantId={id} objectif={objectif} choisirObjectif={choisirObjectif} />)}
          />
          <Route path="/profil" element={exigerSession((id) => <Profil key={id} apprenantId={id} objectif={objectif} choisirObjectif={choisirObjectif} />)} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
      {/* Limites (B1) sur les écrans de travail ; pas sur la page de connexion (UI-6, demande du binôme, 22/12/2026). */}
      {pseudonyme && <EncartLimites />}
      {pseudonyme && <AssistantFlottant key={pseudonyme} apprenantId={pseudonyme} />}
    </div>
  );
}
