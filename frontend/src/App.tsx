/**
 * Composant App : mise en page commune (en-tête, navigation, assistant) et routes des écrans.
 *
 * Écrans publics : l'accueil (/), /inscription. Écrans du compte connecté : bienvenue, exercice, progression,
 * profil ; sans session, retour à l'accueil. Une session ouverte qui arrive sur un écran public est conduite à
 * l'écran de bienvenue s'il reste à voir (juste après l'inscription), sinon à l'exercice. L'objectif choisi par l'apprenant (ou null : le tuteur choisit) est tenu ici et partagé par les écrans.
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression », sans pied de page (12/12/2026) ;
 * objectif choisi par l'apprenant (13/12/2026) ; encart des limites sur tous les écrans (B1, 16/12/2026) ;
 * UI-2 à UI-4 (22/12/2026) : comptes et sessions, écran Profil, assistant flottant épinglable ; UI-6 (22/12/2026) :
 * encart des limites retiré du bas des écrans, déplacé dans la page Profil (demande du binôme) ; ACCUEIL-1
 * (23/12/2026) : écran de bienvenue après l'inscription, destination unique après connexion.
 */
import type { ReactElement } from "react";
import { Link, Navigate, NavLink, Route, Routes } from "react-router";

import { AssistantFlottant } from "./components/AssistantFlottant";
import { Logo } from "./components/Logo";
import { BoutonTheme } from "./components/BoutonTheme";
import { MenuCompte } from "./components/MenuCompte";
import { Accueil } from "./pages/Accueil";
import { Bienvenue } from "./pages/Bienvenue";
import { Exercice } from "./pages/Exercice";
import { Profil } from "./pages/Profil";
import { Progression } from "./pages/Progression";
import { destinationApresConnexion } from "./session/bienvenue";
import { useObjectif } from "./session/objectif";
import { useSession } from "./session/session";

/** Application complète : la session vient de FournisseurSession (main.tsx). */
export function App() {
  const { session } = useSession();
  const pseudonyme = session?.pseudonyme ?? null;
  const [objectif, choisirObjectif] = useObjectif(pseudonyme);

  /** Rend l'écran demandé si une session est ouverte, sinon renvoie à l'accueil. */
  const exigerSession = (ecran: (id: string) => ReactElement) => (pseudonyme ? ecran(pseudonyme) : <Navigate to="/" replace />);
  /** Écran public : une session ouverte est conduite à la bienvenue (s'il reste à la voir) ou à l'exercice. */
  const publique = (ecran: ReactElement) =>
    pseudonyme ? <Navigate to={destinationApresConnexion(window.localStorage, pseudonyme)} replace /> : ecran;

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
        <BoutonTheme />
        {pseudonyme && <MenuCompte pseudonyme={pseudonyme} />}
      </header>
      <main>
        <Routes>
          <Route path="/" element={publique(<Accueil />)} />
          <Route path="/inscription" element={publique(<Accueil key="inscription" modeInitial="inscription" />)} />
          <Route path="/bienvenue" element={exigerSession((id) => <Bienvenue key={id} apprenantId={id} choisirObjectif={choisirObjectif} />)} />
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
      {pseudonyme && <AssistantFlottant key={pseudonyme} apprenantId={pseudonyme} />}
    </div>
  );
}
