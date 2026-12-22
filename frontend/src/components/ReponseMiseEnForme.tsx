/**
 * Composant ReponseMiseEnForme : affiche la réponse du panneau d'aide en blocs lisibles (RAG-7 bis, 22/12/2026).
 *
 * Le découpage est fait par aide/miseEnForme.ts (fonctions pures) : titre de section avec sa référence,
 * paragraphes recomposés, exemples de code dans un cadre à police fixe avec bouton « Copier », listes, code en
 * ligne et accents. Le contenu n'est pas modifié, seule sa présentation. Textes dans textes/aide.ts.
 */
import { useState } from "react";

import { decouperEnLigne, decouperReponse, lireReference } from "../aide/miseEnForme";
import { BOUTON_COPIER, BOUTON_COPIE_FAIT, DUREE_COPIE_MS, PREFIXE_SECTION } from "../textes/aide";

/** Paragraphe ou élément de liste, avec code en ligne et accents (aussi utilisé par le lecteur de mini-cours). */
export function TexteEnLigne({ texte }: { texte: string }) {
  return (
    <>
      {decouperEnLigne(texte).map((m, i) =>
        m.genre === "code" ? <code key={i}>{m.texte}</code> : m.genre === "accent" ? <em key={i}>{m.texte}</em> : <span key={i}>{m.texte}</span>,
      )}
    </>
  );
}

/** Exemple de code du tutoriel, avec bouton de copie. */
function BlocCode({ texte }: { texte: string }) {
  const [copie, setCopie] = useState(false);

  async function copier(): Promise<void> {
    try {
      await navigator.clipboard.writeText(texte);
      setCopie(true);
      window.setTimeout(() => setCopie(false), DUREE_COPIE_MS);
    } catch {
      setCopie(false); // presse-papiers refusé par le navigateur : rien d'autre à faire
    }
  }

  return (
    <div className="aide__code">
      <button type="button" className="aide__copier" onClick={copier}>
        {copie ? BOUTON_COPIE_FAIT : BOUTON_COPIER}
      </button>
      <pre>
        <code>{texte}</code>
      </pre>
    </div>
  );
}

/** Réponse de l'aide mise en forme. */
export function ReponseMiseEnForme({ texte }: { texte: string }) {
  return (
    <div className="aide__texte">
      {decouperReponse(texte).map((bloc, i) => {
        switch (bloc.genre) {
          case "section": {
            const { section } = lireReference(bloc.reference);
            return (
              <h4 key={i} className="aide__section">
                {bloc.titre}
                {section && <span className="aide__repere">{PREFIXE_SECTION} {section}</span>}
              </h4>
            );
          }
          case "code":
            return <BlocCode key={i} texte={bloc.texte} />;
          case "liste":
            return (
              <ul key={i} className="aide__liste">
                {bloc.elements.map((e, j) => (
                  <li key={j}>
                    <TexteEnLigne texte={e} />
                  </li>
                ))}
              </ul>
            );
          default:
            return (
              <p key={i}>
                <TexteEnLigne texte={bloc.texte} />
              </p>
            );
        }
      })}
    </div>
  );
}
