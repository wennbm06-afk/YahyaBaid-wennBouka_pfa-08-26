/**
 * Champ de mot de passe avec bouton « Afficher / Masquer » (étape UI-2, 22/12/2026) ; utilisé par le formulaire de
 * connexion et par la page de profil. `autoComplete` aide le gestionnaire de mots de passe du navigateur.
 */
import { useState } from "react";

import { AFFICHER_MOT_DE_PASSE, MASQUER_MOT_DE_PASSE } from "../textes/compte";

interface ProprietesChamp {
  id: string;
  etiquette: string;
  valeur: string;
  surChangement: (valeur: string) => void;
  autoComplete: "current-password" | "new-password";
  aide?: string;
  invalide?: boolean;
  desactive?: boolean;
}

export function ChampMotDePasse({ id, etiquette, valeur, surChangement, autoComplete, aide, invalide, desactive }: ProprietesChamp) {
  const [visible, setVisible] = useState(false);
  return (
    <div className="champ">
      <label htmlFor={id}>{etiquette}</label>
      <div className="champ__ligne">
        <input
          id={id}
          type={visible ? "text" : "password"}
          value={valeur}
          onChange={(e) => surChangement(e.target.value)}
          autoComplete={autoComplete}
          spellCheck={false}
          aria-invalid={invalide || undefined}
          aria-describedby={aide ? `${id}-aide` : undefined}
          disabled={desactive}
        />
        <button type="button" className="champ__voir" onClick={() => setVisible((v) => !v)} aria-pressed={visible} aria-controls={id}>
          {visible ? MASQUER_MOT_DE_PASSE : AFFICHER_MOT_DE_PASSE}
        </button>
      </div>
      {aide && (
        <p id={`${id}-aide`} className="note">
          {aide}
        </p>
      )}
    </div>
  );
}
