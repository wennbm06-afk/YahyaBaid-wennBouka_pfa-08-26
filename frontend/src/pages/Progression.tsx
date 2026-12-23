/**
 * Écran « progression » : le carnet de l'apprenant. Chiffres clés, carte des compétences du noyau reliées par
 * leurs prérequis, prochain défi avec sa justification, puis le détail par compétence.
 *
 * Une compétence jamais travaillée n'apparaît pas dans GET /etat : elle est affichée à L0 (maîtrise a priori,
 * renvoyée par GET /competences), comme « pas encore travaillée ». Seul le noyau de 15 compétences est montré.
 * La recommandation est lue par l'aperçu, qui n'enregistre rien (journal du 12/12/2026).
 * C'est aussi là que l'apprenant choisit son objectif : la fiche d'une compétence de la carte propose
 * « Travailler cette compétence », qui mène à l'exercice de cette compétence (journal du 13/12/2026).
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression » (12/12/2026) ; objectif (13/12/2026) ;
 * décision du tuteur lue dans l'API, distincte de l'estimation (B1, 16/12/2026) ; POURQUOI-1 (23/12/2026) : la note
 * « Pourquoi cet exercice ? » suit la compétence touchée sur la carte (components/JustificationChoisie.tsx).
 */
import { useState } from "react";
import { useNavigate } from "react-router";

import { lireApercuRecommandation, lireEtat, lireReferentiel } from "../api/tuteur";
import { BandeauObjectif } from "../components/BandeauObjectif";
import { BarreMaitrise } from "../components/BarreMaitrise";
import { CarteCompetences } from "../components/CarteCompetences";
import { Chargement, MessageErreur } from "../components/Etat";
import { JustificationChoisie } from "../components/JustificationChoisie";
import { pourcentage } from "../format";
import { useAppel } from "../hooks/useAppel";

/** Charge en parallèle le référentiel, l'état de l'apprenant et l'aperçu de la prochaine recommandation. */
async function chargerProgression(apprenantId: string, objectif: string | null) {
  const [referentiel, etat, recommandation] = await Promise.all([
    lireReferentiel(),
    lireEtat(apprenantId),
    lireApercuRecommandation(apprenantId, objectif), // aperçu : afficher la progression n'enregistre aucune recommandation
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

interface ProprietesProgression {
  apprenantId: string;
  /** Objectif choisi par l'apprenant, ou null si le tuteur choisit. */
  objectif: string | null;
  /** Choisit un objectif (null : le tuteur choisit). */
  choisirObjectif: (competence: string | null) => void;
}

/** Écran de progression pour l'apprenant donné. */
export function Progression({ apprenantId, objectif, choisirObjectif }: ProprietesProgression) {
  const { chargement, donnees, erreur, relancer } = useAppel(() => chargerProgression(apprenantId, objectif), [apprenantId, objectif]);
  const naviguer = useNavigate();
  // Compétence touchée sur la carte (null : aucune) ; la note sous la carte la suit (POURQUOI-1).
  const [selection, setSelection] = useState<string | null>(null);

  if (chargement) return <Chargement texte="Ouverture de votre carnet…" />;
  if (erreur || !donnees) return <MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} />;

  const { referentiel, etat, recommandation } = donnees;
  const noyau = referentiel.competences.filter((c) => c.noyau);
  const valeur = (id: string) => etat.maitrise[id] ?? referentiel.maitrise_initiale;
  // Décision du tuteur lue dans l'API (B1, 16/12/2026) : l'interface ne compare plus elle-même l'estimation au seuil.
  const declarees = new Set(etat.declarees_maitrisees);
  const maitrisees = noyau.filter((c) => declarees.has(c.id));
  const travaillees = noyau.filter((c) => c.id in etat.maitrise);
  const reussites = etat.historique.filter(([, correct]) => correct).length;
  const nomCompetence = (id: string) => referentiel.competences.find((c) => c.id === id)?.nom ?? id;
  const competenceVisee = recommandation.statut === "ok" ? recommandation.justification.competence ?? null : null;

  /** Une compétence choisie sur la carte devient l'objectif et mène à son exercice ; null rend la main au tuteur. */
  function surChoixObjectif(competence: string | null): void {
    choisirObjectif(competence);
    if (competence) naviguer("/exercice");
  }

  return (
    <div className="progression">
      <section className="progression__tete">
        <div>
          <p className="surtitre">Carnet de {apprenantId}</p>
          <h2 className="titre-affiche">Votre progression</h2>
        </div>
        <div className="chiffres">
          <Chiffre valeur={`${maitrisees.length} / ${noyau.length}`} libelle="déclarées maîtrisées par le tuteur" />
          <Chiffre valeur={`${travaillees.length}`} libelle="compétences travaillées" />
          <Chiffre valeur={`${etat.historique.length}`} libelle="réponses soumises" />
          <Chiffre valeur={etat.historique.length ? pourcentage(reussites / etat.historique.length) : "—"} libelle="réponses justes" />
        </div>
      </section>

      <BandeauObjectif objectif={objectif} nomCompetence={nomCompetence} laisserLeTuteur={() => choisirObjectif(null)} />

      <section className="carte">
        <h3 className="carte__titre">Votre carte des compétences</h3>
        <p className="note">
          Chaque anneau se remplit avec la connaissance estimée (modèle BKT) ; le tuteur déclare une compétence maîtrisée quand
          l'estimation atteint son seuil de décision ({pourcentage(referentiel.seuil_maitrise)}). C'est une estimation, pas une mesure.
          Touchez une compétence pour voir sa fiche et, si vous le souhaitez, en faire votre objectif.
        </p>
        <CarteCompetences
          competences={noyau}
          maitrise={etat.maitrise}
          declarees={etat.declarees_maitrisees}
          avancement={etat.avancement ?? {}}
          maitriseInitiale={referentiel.maitrise_initiale}
          competenceVisee={competenceVisee}
          objectif={objectif}
          prerequisProposes={recommandation.prerequis_proposes.map((p) => p.competence)}
          surChoixObjectif={surChoixObjectif}
          surSelection={setSelection}
        />
      </section>

      <div className="progression__bas">
        {/* Recommandation et état lus au même moment : mêmes maîtrises, affichées sans double arrondi. */}
        <JustificationChoisie
          apprenantId={apprenantId}
          recommandation={recommandation}
          selection={selection}
          competenceVisee={competenceVisee}
          nomCompetence={nomCompetence}
          maitrisesExactes={etat.maitrise}
          travailler={surChoixObjectif}
        />

        <section className="carte detail">
          <h3 className="carte__titre">Détail par compétence</h3>
          <p className="note">Pourcentage : connaissance estimée. Le trait vertical marque le seuil de décision du tuteur.</p>
          {noyau.map((c) => (
            <BarreMaitrise
              key={c.id}
              libelle={`${c.id} · ${c.nom}`}
              valeur={valeur(c.id)}
              seuil={referentiel.seuil_maitrise}
              observee={c.id in etat.maitrise}
              declaree={declarees.has(c.id)}
            />
          ))}
        </section>
      </div>
    </div>
  );
}
