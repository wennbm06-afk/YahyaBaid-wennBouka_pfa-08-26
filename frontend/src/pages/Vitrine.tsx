/**
 * Vitrine publique, page « / » avant toute connexion (VITRINE-1, 23/12/2026, demande du binôme).
 *
 * Elle dit à quoi sert le site avant de demander quoi que ce soit : titre, scène illustrée (éditeur, carte, note
 * du tuteur), quatre étapes, fonctions, mot d'honnêteté sur le prototype, appel final. Les formulaires de compte
 * restent seuls et centrés sur leurs pages (/connexion, /inscription), comme UI-6 l'avait demandé.
 * Un navigateur déjà venu met « Me connecter » en premier (session/bienvenue.ts). Aucun appel à l'API.
 */
import { Link } from "react-router";

import { IconeVitrine } from "../components/IconeVitrine";
import { modeAccueilParDefaut } from "../session/bienvenue";
import { ETAPES_BIENVENUE, TITRE_ETAPES } from "../textes/bienvenue";
import * as T from "../textes/vitrine";

/** Scène décorative : un éditeur qui tape, une mini-carte et la note du tuteur, qui flottent doucement. */
function Scene() {
  return (
    <div className="scene" aria-hidden="true">
      <div className="scene__editeur">
        <div className="scene__barre">
          <span />
          <span />
          <span />
        </div>
        <pre className="scene__code">
          <span className="scene__ligne scene__ligne--1">
            <b>prenom</b> = <i>"Ada"</i>
          </span>
          <span className="scene__ligne scene__ligne--2">
            <b>age</b> = <u>36</u>
          </span>
          <span className="scene__ligne scene__ligne--3">
            <em>print</em>(prenom, age)
          </span>
        </pre>
        <p className="scene__verdict">✓ Tests réussis</p>
      </div>
      <svg className="scene__carte" viewBox="0 0 160 110">
        <path d="M30 80 C 55 80, 55 35, 80 35 S 110 70, 130 30" className="scene__chemin" />
        <circle cx="30" cy="80" r="13" className="scene__noeud scene__noeud--maitrise" />
        <circle cx="80" cy="35" r="13" className="scene__noeud scene__noeud--cours" />
        <circle cx="130" cy="30" r="13" className="scene__noeud" />
        <text x="30" y="84">C01</text>
        <text x="80" y="39">C02</text>
        <text x="130" y="34">C03</text>
      </svg>
      <div className="scene__note">
        <strong>Pourquoi cet exercice ?</strong>
        <span>Place à une nouvelle notion : les variables.</span>
      </div>
    </div>
  );
}

export function Vitrine() {
  const revenant = modeAccueilParDefaut(window.localStorage) === "connexion";
  const premier = revenant ? { a: "/connexion", t: T.BOUTON_RECONNEXION } : { a: "/inscription", t: T.BOUTON_COMMENCER };
  const second = revenant ? { a: "/inscription", t: T.BOUTON_NOUVEAU_COMPTE } : { a: "/connexion", t: T.BOUTON_DEJA_COMPTE };

  return (
    <div className="vitrine">
      <section className="vitrine__heros">
        <div className="vitrine__texte">
          <p className="surtitre">{T.SURTITRE_VITRINE}</p>
          <h1 className="titre-affiche vitrine__titre">
            {T.TITRE_VITRINE_DEBUT} <em>{T.TITRE_VITRINE_ACCENT}</em> {T.TITRE_VITRINE_FIN}
          </h1>
          <p className="vitrine__chapo">{T.CHAPO_VITRINE}</p>
          <div className="vitrine__boutons">
            <Link className="bouton vitrine__principal" to={premier.a}>
              {premier.t}
            </Link>
            <Link className="bouton secondaire" to={second.a}>
              {second.t}
            </Link>
          </div>
          <p className="note">{T.NOTE_VITRINE}</p>
        </div>
        <Scene />
      </section>

      <section className="vitrine__section" aria-labelledby="vitrine-etapes">
        <h2 id="vitrine-etapes" className="vitrine__titre-section">
          {TITRE_ETAPES}
        </h2>
        <ol className="vitrine__etapes">
          {ETAPES_BIENVENUE.map((e, i) => (
            <li key={e.titre} className="carte vitrine__etape" style={{ animationDelay: `${i * 90}ms` }}>
              <span className="vitrine__numero">{i + 1}</span>
              <h3>{e.titre}</h3>
              <p>{e.texte}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="vitrine__section" aria-labelledby="vitrine-fonctions">
        <h2 id="vitrine-fonctions" className="vitrine__titre-section">
          {T.TITRE_FONCTIONS}
        </h2>
        <div className="vitrine__fonctions">
          {T.FONCTIONS_VITRINE.map((f) => (
            <article key={f.titre} className="vitrine__fonction">
              <span className={`vitrine__pictogramme vitrine__pictogramme--${f.icone}`}>
                <IconeVitrine nom={f.icone} />
              </span>
              <h3>{f.titre}</h3>
              <p>{f.texte}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="carte vitrine__honnete">
        <h2 className="vitrine__titre-section">{T.TITRE_HONNETE}</h2>
        <p>{T.TEXTE_HONNETE}</p>
      </section>

      <section className="vitrine__appel">
        <h2 className="titre-affiche">{T.TITRE_APPEL}</h2>
        <p>{T.TEXTE_APPEL}</p>
        <Link className="bouton vitrine__principal" to={premier.a}>
          {premier.t}
        </Link>
      </section>
    </div>
  );
}
