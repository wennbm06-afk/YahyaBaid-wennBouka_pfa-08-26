/**
 * Écran de bienvenue (ACCUEIL-1, 23/12/2026, demande du binôme) : montré une fois, juste après l'inscription.
 *
 * Il dit à quoi sert le site en quatre étapes, puis laisse choisir par où commencer : laisser le tuteur choisir
 * (objectif remis à null, puis l'exercice) ou ouvrir la carte pour choisir soi-même. L'écran est marqué vu dès
 * qu'il s'affiche (session/bienvenue.ts) : quitté par le menu, il ne revient pas à chaque connexion. Aucun appel
 * à l'API : les textes sont dans textes/bienvenue.ts.
 */
import { useEffect } from "react";
import { useNavigate } from "react-router";

import { bienvenueVue, CHEMIN_EXERCICE, CHEMIN_PROGRESSION } from "../session/bienvenue";
import {
  BOUTON_CARTE,
  BOUTON_TUTEUR,
  CHAPO_BIENVENUE,
  ETAPES_BIENVENUE,
  NOTE_CARTE,
  NOTE_TUTEUR,
  SURTITRE_BIENVENUE,
  TITRE_BIENVENUE,
  TITRE_CHOIX,
  TITRE_ETAPES,
} from "../textes/bienvenue";

interface Props {
  apprenantId: string;
  choisirObjectif: (competence: string | null) => void;
}

export function Bienvenue({ apprenantId, choisirObjectif }: Props) {
  const naviguer = useNavigate();

  // Montré une fois : vu dès l'affichage, quelle que soit la façon de le quitter.
  useEffect(() => bienvenueVue(window.localStorage, apprenantId), [apprenantId]);

  function commencer(chemin: string): void {
    naviguer(chemin, { replace: true });
  }

  function laisserLeTuteur(): void {
    choisirObjectif(null); // le tuteur choisit : aucun objectif
    commencer(CHEMIN_EXERCICE);
  }

  return (
    <section className="bienvenue">
      <header className="bienvenue__entete">
        <p className="surtitre">{SURTITRE_BIENVENUE}</p>
        <h2 className="titre-affiche">{TITRE_BIENVENUE.replace("{p}", apprenantId)}</h2>
        <p className="bienvenue__chapo">{CHAPO_BIENVENUE}</p>
      </header>

      <section className="carte bienvenue__etapes" aria-labelledby="bienvenue-etapes">
        <h3 id="bienvenue-etapes" className="carte__titre">
          {TITRE_ETAPES}
        </h3>
        <ol className="bienvenue__liste">
          {ETAPES_BIENVENUE.map((etape, i) => (
            <li key={etape.titre} className="bienvenue__etape">
              <span className="bienvenue__numero" aria-hidden="true">
                {i + 1}
              </span>
              <div>
                <p className="bienvenue__titre-etape">{etape.titre}</p>
                <p className="bienvenue__texte">{etape.texte}</p>
              </div>
            </li>
          ))}
        </ol>
      </section>

      <section className="bienvenue__choix" aria-labelledby="bienvenue-choix">
        <h3 id="bienvenue-choix" className="carte__titre">
          {TITRE_CHOIX}
        </h3>
        <div className="bienvenue__options">
          <div className="bienvenue__option">
            <button type="button" onClick={laisserLeTuteur}>
              {BOUTON_TUTEUR}
            </button>
            <p className="note">{NOTE_TUTEUR}</p>
          </div>
          <div className="bienvenue__option">
            <button type="button" className="secondaire" onClick={() => commencer(CHEMIN_PROGRESSION)}>
              {BOUTON_CARTE}
            </button>
            <p className="note">{NOTE_CARTE}</p>
          </div>
        </div>
      </section>
    </section>
  );
}
