/**
 * Menu du compte dans l'en-tête (étape UI-2, 22/12/2026) : avatar et pseudonyme ; un clic ouvre « Mon profil » et
 * « Se déconnecter ». Se ferme par Échap ou par un clic ailleurs. La déconnexion ferme la session côté serveur.
 */
import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router";

import { useSession } from "../session/session";
import { MENU_PROFIL, MENU_SE_DECONNECTER } from "../textes/compte";

export function MenuCompte({ pseudonyme }: { pseudonyme: string }) {
  const { fermer } = useSession();
  const naviguer = useNavigate();
  const [ouvert, setOuvert] = useState(false);
  const zone = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!ouvert) return;
    function surClic(e: MouseEvent): void {
      if (zone.current && !zone.current.contains(e.target as Node)) setOuvert(false);
    }
    function surTouche(e: KeyboardEvent): void {
      if (e.key === "Escape") setOuvert(false);
    }
    document.addEventListener("mousedown", surClic);
    document.addEventListener("keydown", surTouche);
    return () => {
      document.removeEventListener("mousedown", surClic);
      document.removeEventListener("keydown", surTouche);
    };
  }, [ouvert]);

  async function seDeconnecter(): Promise<void> {
    setOuvert(false);
    await fermer();
    naviguer("/", { replace: true });
  }

  return (
    <div className="profil" ref={zone}>
      <button type="button" className="profil__bouton" aria-haspopup="menu" aria-expanded={ouvert} onClick={() => setOuvert((o) => !o)}>
        <span className="profil__avatar" aria-hidden="true">
          {pseudonyme.charAt(0).toUpperCase()}
        </span>
        <span className="pseudonyme">{pseudonyme}</span>
        <span className="profil__chevron" aria-hidden="true">
          ▾
        </span>
      </button>
      {ouvert && (
        <div className="profil__menu" role="menu">
          <Link role="menuitem" to="/profil" onClick={() => setOuvert(false)}>
            {MENU_PROFIL}
          </Link>
          <button type="button" role="menuitem" className="profil__deconnexion" onClick={seDeconnecter}>
            {MENU_SE_DECONNECTER}
          </button>
        </div>
      )}
    </div>
  );
}
