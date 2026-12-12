/**
 * Écran « progression » : maîtrise par compétence (barres) et justification de la recommandation en cours.
 *
 * Une compétence jamais travaillée n'apparaît pas dans GET /etat : elle est affichée à L0 (maîtrise a priori,
 * renvoyée par GET /competences), avec la mention « non travaillée ». Le noyau de 15 compétences est montré
 * d'abord ; les 5 compétences d'extension ne servent pas au démonstrateur.
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */
import { lireApercuRecommandation, lireEtat, lireReferentiel } from "../api/tuteur";
import { BarreMaitrise } from "../components/BarreMaitrise";
import { CarteJustification } from "../components/CarteJustification";
import { Chargement, MessageErreur } from "../components/Etat";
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

/** Écran de progression pour l'apprenant donné. */
export function Progression({ apprenantId }: { apprenantId: string }) {
  const { chargement, donnees, erreur, relancer } = useAppel(() => chargerProgression(apprenantId), [apprenantId]);

  if (chargement) return <Chargement />;
  if (erreur || !donnees) return <MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} />;

  const { referentiel, etat, recommandation } = donnees;
  const noyau = referentiel.competences.filter((c) => c.noyau);
  const maitrisees = noyau.filter((c) => (etat.maitrise[c.id] ?? referentiel.maitrise_initiale) >= referentiel.seuil_maitrise);
  const nomCompetence = (id: string) => referentiel.competences.find((c) => c.id === id)?.nom ?? id;

  return (
    <div className="progression">
      <section className="carte">
        <h2>Votre progression</h2>
        <p>
          {maitrisees.length} compétence(s) maîtrisée(s) sur {noyau.length} · {etat.historique.length} réponse(s) soumise(s).
          Le trait vertical marque le seuil de maîtrise.
        </p>
        {noyau.map((c) => (
          <BarreMaitrise
            key={c.id}
            libelle={`${c.id} · ${c.nom}`}
            valeur={etat.maitrise[c.id] ?? referentiel.maitrise_initiale}
            seuil={referentiel.seuil_maitrise}
            observee={c.id in etat.maitrise}
          />
        ))}
      </section>
      {/* Recommandation et état lus au même moment : mêmes maîtrises, affichées sans double arrondi. */}
      <CarteJustification recommandation={recommandation} nomCompetence={nomCompetence} maitrisesExactes={etat.maitrise} />
    </div>
  );
}
