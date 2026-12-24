/**
 * Message « Compétence bouclée » après une réponse juste (FIN-1, 23/12/2026, suggestion de l'analyse globale) :
 * relit GET /etat et ne s'affiche que si tous les exercices de la compétence sont réussis (avancement, PARCOURS-1).
 * Il distingue « exercices tous réussis » de la décision du tuteur (« déclarée maîtrisée », estimation BKT) et
 * annonce la suite : la règle PARCOURS-1 ouvre alors une autre compétence. Rien n'est écrit.
 */
import { Link } from "react-router";

import { lireEtat } from "../api/tuteur";
import { useAppel } from "../hooks/useAppel";
import * as P from "../textes/parcours";
import { IconeVitrine } from "./IconeVitrine";

interface Props {
  apprenantId: string;
  competence: string;
  nomCompetence: (id: string) => string;
}

export function CompetenceTerminee({ apprenantId, competence, nomCompetence }: Props) {
  const { donnees } = useAppel(() => lireEtat(apprenantId), [apprenantId, competence]);
  const a = donnees?.avancement?.[competence];
  if (!donnees || !a || a.total === 0 || a.valides < a.total) return null;
  const maitrisee = donnees.declarees_maitrisees.includes(competence);
  return (
    <section className="carte competence-terminee" role="status">
      <span className="competence-terminee__icone"><IconeVitrine nom="etoile" taille={28} /></span>
      <div>
        <h3 className="carte__titre">{P.TITRE_TERMINEE}</h3>
        <p>
          {P.TEXTE_TERMINEE.replace("{t}", String(a.total)).replace("{c}", `${competence} · ${nomCompetence(competence)}`)}{" "}
          {maitrisee ? P.TEXTE_TERMINEE_MAITRISEE : P.TEXTE_TERMINEE_ESTIMATION}
        </p>
        <p className="note">
          {P.TEXTE_TERMINEE_SUITE} <Link to="/progression">{P.LIEN_TERMINEE_CARTE}</Link>
        </p>
      </div>
    </section>
  );
}
