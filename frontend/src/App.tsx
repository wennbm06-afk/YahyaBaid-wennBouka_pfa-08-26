/**
 * Composant App : mise en page commune (en-tête, navigation, assistant) et routes des écrans.
 *
 * Écrans publics : la vitrine (/), /connexion, /inscription. Écrans du compte connecté : accueil, exercice,
 * progression, profil ; sans session, retour à /connexion (le formulaire y dit si la session a expiré). Une session
 * ouverte qui arrive sur un écran public est conduite à son accueil (/accueil), après chaque connexion. L'objectif choisi par l'apprenant (ou null : le tuteur choisit) est tenu ici et partagé par les écrans.
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression », sans pied de page (12/12/2026) ;
 * objectif choisi par l'apprenant (13/12/2026) ; encart des limites sur tous les écrans (B1, 16/12/2026) ;
 * UI-2 à UI-4 (22/12/2026) : comptes et sessions, écran Profil, assistant flottant épinglable ; UI-6 (22/12/2026) :
 * encart des limites retiré du bas des écrans, déplacé dans la page Profil (demande du binôme) ; ACCUEIL-1
 * (23/12/2026) : écran de bienvenue après l'inscription, destination unique après connexion ; VITRINE-1 et ACCUEIL-2
 * (23/12/2026) : vitrine publique en « / », formulaires en /connexion et /inscription, accueil de l'apprenant en
 * /accueil après chaque connexion (« Bienvenue » la première fois) ; /bienvenue y renvoie.
 */
import type { ReactElement } from "react";
import { Link, Navigate, NavLink, Route, Routes } from "react-router";

import { AssistantFlottant } from "./components/AssistantFlottant";
import { Logo } from "./components/Logo";
import { BoutonTheme } from "./components/BoutonTheme";
import { MenuCompte } from "./components/MenuCompte";
import { Accueil } from "./pages/Accueil";
import { AccueilApprenant } from "./pages/AccueilApprenant";
import { Exercice } from "./pages/Exercice";
import { Profil } from "./pages/Profil";
import { Progression } from "./pages/Progression";
import { Vitrine } from "./pages/Vitrine";
import { CHEMIN_ACCUEIL } from "./session/bienvenue";
import { useObjectif } from "./session/objectif";
import { useSession } from "./session/session";

/** Application complète : la session vient de FournisseurSession (main.tsx). */
export function App() {
  const { session } = useSession();
  const pseudonyme = session?.pseudonyme ?? null;
  const [objectif, choisirObjectif] = useObjectif(pseudonyme);

  /** Rend l'écran demandé si une session est ouverte, sinon renvoie à l'accueil. */
  const exigerSession = (ecran: (id: string) => ReactElement) => (pseudonyme ? ecran(pseudonyme) : <Navigate to="/connexion" replace />);
  /** Écran public : une session ouverte est conduite à son accueil. */
  const publique = (ecran: ReactElement) => (pseudonyme ? <Navigate to={CHEMIN_ACCUEIL} replace /> : ecran);

  return (
    <div className="page">
      <header className="entete">
        <Link to={pseudonyme ? CHEMIN_ACCUEIL : "/"} className="marque">
          <Logo />
          <span className="marque__nom">Tuteur Python</span>
        </Link>
        {pseudonyme && (
          <nav aria-label="Navigation principale" className="navigation">
            <NavLink to={CHEMIN_ACCUEIL}>Accueil</NavLink>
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
          <Route path="/" element={publique(<Vitrine />)} />
          <Route path="/connexion" element={publique(<Accueil key="connexion" modeInitial="connexion" />)} />
          <Route path="/inscription" element={publique(<Accueil key="inscription" modeInitial="inscription" />)} />
          <Route path={CHEMIN_ACCUEIL} element={exigerSession((id) => <AccueilApprenant key={id} apprenantId={id} objectif={objectif} />)} />
          <Route path="/bienvenue" element={<Navigate to={CHEMIN_ACCUEIL} replace />} />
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
