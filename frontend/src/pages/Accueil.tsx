/**
 * Écran d'accueil : présentation du tuteur et saisie du pseudonyme (aucune donnée personnelle).
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression » (12/12/2026).
 */
import { type FormEvent, useState } from "react";
import { useNavigate } from "react-router";

import { pseudonymeValide } from "../session/pseudonyme";

interface ProprietesAccueil {
  /** Pseudonyme déjà connu (visite précédente), ou null. */
  pseudonyme: string | null;
  /** Enregistre le pseudonyme ; renvoie faux s'il est invalide. */
  definirPseudonyme: (texte: string) => boolean;
}

/** Les trois temps d'une séance, affichés sous le formulaire. */
const ETAPES = [
  {
    titre: "Un défi à votre mesure",
    texte: "Choisissez la compétence à travailler, ou laissez le tuteur choisir : l'exercice suit votre connaissance estimée, et il dit pourquoi.",
  },
  { titre: "Du vrai code", texte: "Vous écrivez du Python ; il est exécuté et testé sur le serveur, dans un bac à sable." },
  { titre: "Une carte qui se remplit", texte: "Chaque réponse met à jour votre connaissance estimée, compétence par compétence." },
];

/** Illustration décorative : quelques compétences reliées, à différents degrés de maîtrise. */
function Illustration() {
  const noeuds = [
    { x: 40, y: 120, v: 1 },
    { x: 120, y: 60, v: 0.95 },
    { x: 130, y: 170, v: 0.6 },
    { x: 220, y: 110, v: 0.35 },
    { x: 300, y: 50, v: 0.15 },
    { x: 305, y: 175, v: 0.15 },
  ];
  const arcs = [[0, 1], [0, 2], [1, 3], [2, 3], [3, 4], [3, 5]];
  const r = 20;
  const c = 2 * Math.PI * r;
  return (
    <svg className="illustration" viewBox="0 0 345 230" aria-hidden="true">
      {arcs.map(([a, b]) => (
        <path
          key={`${a}-${b}`}
          className="illustration__arc"
          d={`M ${noeuds[a].x} ${noeuds[a].y} C ${(noeuds[a].x + noeuds[b].x) / 2} ${noeuds[a].y}, ${(noeuds[a].x + noeuds[b].x) / 2} ${noeuds[b].y}, ${noeuds[b].x} ${noeuds[b].y}`}
        />
      ))}
      {noeuds.map((n, i) => (
        <g key={i} transform={`translate(${n.x} ${n.y})`} className={`illustration__noeud illustration__noeud--${i}`}>
          <circle r={r} className="illustration__fond" />
          <circle r={r} className="illustration__anneau" strokeDasharray={`${c * n.v} ${c}`} transform="rotate(-90)" />
        </g>
      ))}
    </svg>
  );
}

/** Présentation et formulaire de pseudonyme ; une fois validé, conduit à l'exercice recommandé. */
export function Accueil({ pseudonyme, definirPseudonyme }: ProprietesAccueil) {
  const [saisie, setSaisie] = useState(pseudonyme ?? "");
  const [erreur, setErreur] = useState<string | null>(null);
  const naviguer = useNavigate();

  function valider(evenement: FormEvent): void {
    evenement.preventDefault();
    const texte = saisie.trim();
    if (!definirPseudonyme(texte)) {
      setErreur("De 3 à 32 caractères : lettres sans accent, chiffres, « - » ou « _ ».");
      return;
    }
    naviguer("/exercice");
  }

  return (
    <div className="accueil">
      <section className="accueil__heros">
        <div className="accueil__texte">
          <p className="surtitre">Tuteur pédagogique · Python</p>
          <h2 className="titre-affiche">
            Apprendre Python, <em>une compétence</em> après l'autre.
          </h2>
          <p className="accueil__chapo">
            Un carnet qui suit vos progrès et vous propose, à chaque pas, un exercice choisi selon votre connaissance estimée.
          </p>

          <form className="formulaire-pseudonyme" onSubmit={valider} noValidate>
            <label htmlFor="pseudonyme">Votre pseudonyme</label>
            <div className="formulaire-pseudonyme__ligne">
              <input
                id="pseudonyme"
                value={saisie}
                onChange={(e) => {
                  setSaisie(e.target.value);
                  setErreur(null);
                }}
                placeholder="ex. renard-42"
                autoComplete="off"
                spellCheck={false}
                aria-invalid={erreur !== null || (saisie !== "" && !pseudonymeValide(saisie.trim()))}
                aria-describedby="aide-pseudonyme"
              />
              <button type="submit">Commencer</button>
            </div>
            {erreur && (
              <p className="erreur-champ" role="alert">
                {erreur}
              </p>
            )}
            <p id="aide-pseudonyme" className="note">
              Ni nom ni adresse électronique : le pseudonyme suffit à retrouver votre carnet.
            </p>
          </form>
        </div>
        <Illustration />
      </section>

      <ol className="etapes">
        {ETAPES.map((e, i) => (
          <li key={e.titre} className="etape">
            <span className="etape__numero">{i + 1}</span>
            <h3>{e.titre}</h3>
            <p>{e.texte}</p>
          </li>
        ))}
      </ol>
    </div>
  );
}
