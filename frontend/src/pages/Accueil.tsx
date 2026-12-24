/**
 * Écran d'accueil : titre court et formulaire de compte, centrés (aucune donnée personnelle).
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression » (12/12/2026) ; UI-2 (22/12/2026) :
 * connexion ou inscription (pseudonyme unique et mot de passe) au lieu du pseudonyme seul ; UI-6 (22/12/2026) :
 * formulaire centré, illustration et trois étapes retirées à la demande du binôme ; ACCUEIL-1 (23/12/2026) : un
 * navigateur où aucune session n'a jamais été ouverte s'ouvre sur « Créer un compte » ; VITRINE-1 (23/12/2026) :
 * page des formulaires (/connexion, /inscription), la vitrine publique occupant « / ».
 */
import { FormulaireCompte, type ModeCompte } from "../components/FormulaireCompte";
import { modeAccueilParDefaut } from "../session/bienvenue";

/**
 * Formulaire de compte (connexion ou inscription). Sans mode imposé (/inscription l'impose), l'onglet dépend de ce
 * que ce navigateur a déjà vu (session/bienvenue.ts).
 */
export function Accueil({ modeInitial }: { modeInitial?: ModeCompte }) {
  return (
    <section className="accueil">
      <p className="surtitre">Tuteur pédagogique · Python</p>
      <h2 className="titre-affiche">
        Apprendre Python, <em>une compétence</em> après l'autre.
      </h2>
      <p className="accueil__chapo">
        Un carnet qui suit vos progrès et vous propose, à chaque pas, un exercice choisi selon votre connaissance estimée.
      </p>
      <FormulaireCompte modeInitial={modeInitial ?? modeAccueilParDefaut(window.localStorage)} />
    </section>
  );
}
