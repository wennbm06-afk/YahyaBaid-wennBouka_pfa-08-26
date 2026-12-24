/**
 * Onglet « Progression » du téléphone (MOBILE-3, 24/12/2026) : même contenu et mêmes règles que la page web
 * (frontend/src/pages/Progression.tsx) : chiffres, bandeau de l'objectif, carte des compétences, note du tuteur
 * (celle de la compétence touchée, avec « Travailler cette compétence », comme JustificationChoisie), détail par
 * compétence. GET /referentiel, GET /etat et l'aperçu de la recommandation : afficher la progression n'enregistre
 * rien. Choisir une compétence en fait l'objectif et ouvre l'onglet Exercice. Relu au retour sur l'onglet.
 */
import { router } from "expo-router";
import { useState } from "react";
import { StyleSheet, Text, View } from "react-native";

import { lireApercuRecommandation, lireEtat, lireReferentiel } from "../../../frontend/src/api/tuteur";
import { pourcentage } from "../../../frontend/src/format";
import { useAppel } from "../../../frontend/src/hooks/useAppel";
import { BOUTON_RELEVER, BOUTON_TRAVAILLER, CHARGEMENT_SELECTION, PREAMBULE_SELECTION } from "../../../frontend/src/textes/motivation";
import * as T from "../../../frontend/src/textes/progression";
import type { Recommandation } from "../../../frontend/src/types/api";
import { Bouton, Carte, Chargement, Ecran, EnTete, MessageErreur, Texte } from "../../src/composants/base";
import { CarteCompetences } from "../../src/composants/carte/CarteCompetences";
import { BandeauObjectif } from "../../src/composants/exercice/Enonce";
import { CarteJustification } from "../../src/composants/exercice/Justification";
import { useRelireAuRetour } from "../../src/outils/focus";
import { useObjectifCourant } from "../../src/session/objectif";
import { useSession } from "../../src/session/session";
import { POLICE_TITRE, RAYONS, useCouleurs } from "../../src/theme/couleurs";

async function charger(apprenantId: string, objectif: string | null) {
  const [referentiel, etat, recommandation] = await Promise.all([
    lireReferentiel(),
    lireEtat(apprenantId),
    lireApercuRecommandation(apprenantId, objectif),
  ]);
  return { referentiel, etat, recommandation };
}

export default function EcranProgression() {
  const { session } = useSession();
  if (!session) return null;
  return <Progression apprenantId={session.pseudonyme} />;
}

type Nom = (id: string) => string;

/** Note du tuteur pour une compétence touchée sur la carte (aperçu avec cet objectif). */
function NoteSelection({ apprenantId, selection, nom, maitrises, travailler }: { apprenantId: string; selection: string; nom: Nom; maitrises: Record<string, number>; travailler: (id: string) => void }) {
  const { chargement, donnees, erreur, relancer } = useAppel(() => lireApercuRecommandation(apprenantId, selection), [apprenantId, selection]);
  if (chargement) return <Chargement texte={CHARGEMENT_SELECTION} />;
  if (erreur || !donnees) return <MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} />;
  return (
    <CarteJustification recommandation={donnees} nomCompetence={nom} maitrisesExactes={maitrises}
                        preambule={PREAMBULE_SELECTION.replace("{c}", `${selection} · ${nom(selection)}`)}
                        action={donnees.statut === "ok" ? <Bouton titre={BOUTON_TRAVAILLER} surAppui={() => travailler(selection)} /> : null} />
  );
}

/** Barre de l'estimation d'une compétence, avec le seuil de décision. */
function Barre({ libelle, valeur, seuil, observee, declaree }: { libelle: string; valeur: number; seuil: number; observee: boolean; declaree: boolean }) {
  const c = useCouleurs();
  const etat = !observee ? T.BARRE_NON_TRAVAILLEE : declaree ? T.BARRE_DECLAREE : T.BARRE_EN_COURS;
  return (
    <View style={styles.barre} accessible accessibilityLabel={`${libelle} : ${T.BARRE_VALEUR.replace("{v}", pourcentage(valeur)).replace("{e}", etat)}`}>
      <Texte>{libelle}</Texte>
      <Text style={{ color: declaree ? c.sauge : c.encreDouce, fontSize: 14, fontWeight: declaree ? "700" : "400" }}>
        {T.BARRE_VALEUR.replace("{v}", pourcentage(valeur)).replace("{e}", etat)}
      </Text>
      <View style={[styles.piste, { backgroundColor: c.papierFonce }]}>
        <View style={{ width: `${valeur * 100}%`, height: "100%", borderRadius: 5, backgroundColor: observee ? (declaree ? c.sauge : c.miel) : c.apriori }} />
        <View style={[styles.seuil, { left: `${seuil * 100}%`, backgroundColor: c.encre }]} />
      </View>
    </View>
  );
}

function Progression({ apprenantId }: { apprenantId: string }) {
  const c = useCouleurs();
  const [objectif, choisirObjectif] = useObjectifCourant();
  const { chargement, donnees, erreur, relancer } = useAppel(() => charger(apprenantId, objectif), [apprenantId, objectif]);
  useRelireAuRetour(relancer);
  const [selection, setSelection] = useState<string | null>(null);

  if (chargement && !donnees) return <Ecran><Chargement texte={T.CHARGEMENT_PROGRESSION} /></Ecran>;
  if (erreur || !donnees) return <Ecran><MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} /></Ecran>;

  const { referentiel, etat, recommandation } = donnees;
  const noyau = referentiel.competences.filter((k) => k.noyau);
  const declarees = new Set(etat.declarees_maitrisees);
  const reussites = etat.historique.filter(([, ok]) => ok).length;
  const nom = (id: string) => referentiel.competences.find((k) => k.id === id)?.nom ?? id;
  const visee = recommandation.statut === "ok" ? recommandation.justification.competence ?? null : null;
  const travailler = (competence: string | null) => {
    choisirObjectif(competence);
    if (competence) router.navigate("/exercice");
  };
  const noteTuteur = (r: Recommandation) => (
    <CarteJustification recommandation={r} nomCompetence={nom} maitrisesExactes={etat.maitrise}
                        action={r.statut === "ok" ? <Bouton titre={BOUTON_RELEVER} surAppui={() => router.navigate("/exercice")} /> : null} />
  );

  return (
    <Ecran>
      <EnTete surtitre={T.SURTITRE_PROGRESSION.replace("{p}", apprenantId)} titre={T.TITRE_PROGRESSION} />
      <View style={styles.chiffres}>
        {[
          [`${noyau.filter((k) => declarees.has(k.id)).length} / ${noyau.length}`, T.CHIFFRE_DECLAREES],
          [String(noyau.filter((k) => k.id in etat.maitrise).length), T.CHIFFRE_TRAVAILLEES],
          [String(etat.historique.length), T.CHIFFRE_SOUMISES],
          [etat.historique.length ? pourcentage(reussites / etat.historique.length) : "—", T.CHIFFRE_JUSTES],
        ].map(([valeur, libelle]) => (
          <View key={libelle} style={[styles.chiffre, { backgroundColor: c.carte, borderColor: c.trait }]}>
            <Text style={[styles.valeur, { color: c.encre }]}>{valeur}</Text>
            <Text style={{ color: c.encreDouce, fontSize: 12, textAlign: "center" }}>{libelle}</Text>
          </View>
        ))}
      </View>
      <BandeauObjectif objectif={objectif} nomCompetence={nom} laisserLeTuteur={() => choisirObjectif(null)} />
      <Carte titre={T.TITRE_CARTE}>
        <Texte doux>{T.NOTE_CARTE.replace("{s}", pourcentage(referentiel.seuil_maitrise))}</Texte>
        <CarteCompetences competences={noyau} maitrise={etat.maitrise} declarees={etat.declarees_maitrisees} avancement={etat.avancement ?? {}}
                          maitriseInitiale={referentiel.maitrise_initiale} competenceVisee={visee} objectif={objectif}
                          prerequisProposes={recommandation.prerequis_proposes.map((q) => q.competence)}
                          surChoixObjectif={travailler} surSelection={setSelection} />
      </Carte>
      {selection && selection !== visee ? (
        <NoteSelection key={selection} apprenantId={apprenantId} selection={selection} nom={nom} maitrises={etat.maitrise} travailler={travailler} />
      ) : (
        noteTuteur(recommandation)
      )}
      <Carte titre={T.TITRE_DETAIL}>
        <Texte doux>{T.NOTE_DETAIL}</Texte>
        {noyau.map((k) => (
          <Barre key={k.id} libelle={`${k.id} · ${k.nom}`} valeur={etat.maitrise[k.id] ?? referentiel.maitrise_initiale}
                 seuil={referentiel.seuil_maitrise} observee={k.id in etat.maitrise} declaree={declarees.has(k.id)} />
        ))}
      </Carte>
    </Ecran>
  );
}

const styles = StyleSheet.create({
  chiffres: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  chiffre: { flexGrow: 1, flexBasis: "45%", alignItems: "center", paddingVertical: 10, borderRadius: RAYONS.petit, borderWidth: 1, gap: 2 },
  valeur: { fontSize: 22, fontFamily: POLICE_TITRE },
  barre: { gap: 4 },
  piste: { height: 10, borderRadius: 5, overflow: "hidden" },
  seuil: { position: "absolute", top: 0, bottom: 0, width: 2 },
});
