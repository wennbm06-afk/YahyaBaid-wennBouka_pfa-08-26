/**
 * Écran « progression » : le carnet de l'apprenant. Chiffres clés, carte des compétences du noyau reliées par
 * leurs prérequis, prochain défi avec sa justification, puis le détail par compétence.
 *
 * Une compétence jamais travaillée n'apparaît pas dans GET /etat : elle est affichée à L0 (maîtrise a priori,
 * renvoyée par GET /competences), comme « pas encore travaillée ». Seul le noyau de 15 compétences est montré.
 * La recommandation est lue par l'aperçu, qui n'enregistre rien (journal du 12/12/2026).
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression » (12/12/2026).
 */
import { Link } from "react-router";

import { lireApercuRecommandation, lireEtat, lireReferentiel } from "../api/tuteur";
import { BarreMaitrise } from "../components/BarreMaitrise";
import { CarteCompetences } from "../components/CarteCompetences";
import { CarteJustification } from "../components/CarteJustification";
import { Chargement, MessageErreur } from "../components/Etat";
import { pourcentage } from "../format";
import { useAppel } from "../hooks/useAppel";

/** Charge en parallèle le référentiel, l'état de l'apprenant et l'aperçu de la prochaine recommandation. */
async function chargerProgression(apprenantId: string) {
  const [referentiel, etat, recommandation] = await Promise.all([
    lireReferentiel(),
    lireEtat(apprenantId),
    lireApercuRecommandation(apprenantId), // aperçu : afficher la progression n'enregistre aucune recommandation
  ]);
  return { referentiel, etat, recommandation };
}

/** Un chiffre clé du carnet. */
function Chiffre({ valeur, libelle }: { valeur: string; libelle: string }) {
  return (
    <div className="chiffre">
      <span className="chiffre__valeur">{valeur}</span>
      <span className="chiffre__libelle">{libelle}</span>
    </div>
  );
}

/** Écran de progression pour l'apprenant donné. */
export function Progression({ apprenantId }: { apprenantId: string }) {
  const { chargement, donnees, erreur, relancer } = useAppel(() => chargerProgression(apprenantId), [apprenantId]);

  if (chargement) return <Chargement texte="Ouverture de votre carnet…" />;
  if (erreur || !donnees) return <MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} />;

  const { referentiel, etat, recommandation } = donnees;
  const noyau = referentiel.competences.filter((c) => c.noyau);
  const valeur = (id: string) => etat.maitrise[id] ?? referentiel.maitrise_initiale;
  const maitrisees = noyau.filter((c) => valeur(c.id) >= referentiel.seuil_maitrise);
  const travaillees = noyau.filter((c) => c.id in etat.maitrise);
  const reussites = etat.historique.filter(([, correct]) => correct).length;
  const nomCompetence = (id: string) => referentiel.competences.find((c) => c.id === id)?.nom ?? id;
  const competenceVisee = recommandation.statut === "ok" ? recommandation.justification.competence ?? null : null;

  return (
    <div className="progression">
      <section className="progression__tete">
        <div>
          <p className="surtitre">Carnet de {apprenantId}</p>
          <h2 className="titre-affiche">Votre progression</h2>
        </div>
        <div className="chiffres">
          <Chiffre valeur={`${maitrisees.length} / ${noyau.length}`} libelle="compétences maîtrisées" />
          <Chiffre valeur={`${travaillees.length}`} libelle="compétences travaillées" />
          <Chiffre valeur={`${etat.historique.length}`} libelle="réponses soumises" />
          <Chiffre valeur={etat.historique.length ? pourcentage(reussites / etat.historique.length) : "—"} libelle="réponses justes" />
        </div>
      </section>

      <section className="carte">
        <h3 className="carte__titre">Votre carte des compétences</h3>
        <p className="note">
          Chaque anneau se remplit avec la maîtrise estimée ; une compétence est maîtrisée au-delà de {pourcentage(referentiel.seuil_maitrise)}.
          Touchez une compétence pour voir sa fiche.
        </p>
        <CarteCompetences
          competences={noyau}
          maitrise={etat.maitrise}
          seuil={referentiel.seuil_maitrise}
          maitriseInitiale={referentiel.maitrise_initiale}
          competenceVisee={competenceVisee}
        />
      </section>

      <div className="progression__bas">
        {/* Recommandation et état lus au même moment : mêmes maîtrises, affichées sans double arrondi. */}
        <CarteJustification
          recommandation={recommandation}
          nomCompetence={nomCompetence}
          maitrisesExactes={etat.maitrise}
          action={
            recommandation.statut === "ok" && (
              <Link className="bouton" to="/exercice">
                Relever le défi
              </Link>
            )
          }
        />

        <section className="carte detail">
          <h3 className="carte__titre">Détail par compétence</h3>
          <p className="note">Le trait vertical marque le seuil de maîtrise.</p>
          {noyau.map((c) => (
            <BarreMaitrise
              key={c.id}
              libelle={`${c.id} · ${c.nom}`}
              valeur={valeur(c.id)}
              seuil={referentiel.seuil_maitrise}
              observee={c.id in etat.maitrise}
            />
          ))}
        </section>
      </div>
    </div>
  );
}
