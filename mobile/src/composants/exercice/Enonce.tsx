/**
 * Haut de l'écran d'exercice, sur téléphone (MOBILE-2, 24/12/2026) : bandeau de l'objectif, énoncé (avec la
 * difficulté), poste de travail (éditeur et « Soumettre ») et « Objectif atteint ». Mêmes textes et mêmes règles que
 * le web (frontend/src/components : BandeauObjectif, EnonceExercice, Difficulte, PosteTravail, ObjectifAtteint) ;
 * « Choisir sur la carte » ouvre l'onglet Carte.
 */
import { router } from "expo-router";
import { StyleSheet, Text, View } from "react-native";

import { BOUTON_REVOIR } from "../../../../frontend/src/textes/cours";
import * as E from "../../../../frontend/src/textes/exercice";
import type { ExercicePublic } from "../../../../frontend/src/types/api";
import { LIBELLE_EDITEUR } from "../../textes/mobile";
import { POLICE_CODE, POLICE_TITRE, useCouleurs } from "../../theme/couleurs";
import { Bouton, Carte, Lien, Pastille, Texte } from "../base";
import { EditeurCode } from "../EditeurCode";

type Nom = (id: string) => string;

/** Points de difficulté (pleins jusqu'au niveau). */
export function Difficulte({ niveau, maximum = 3 }: { niveau: number; maximum?: number }) {
  const c = useCouleurs();
  return (
    <View style={styles.ligne} accessibilityLabel={E.LIBELLE_DIFFICULTE.replace("{n}", String(niveau)).replace("{m}", String(maximum))}>
      {Array.from({ length: maximum }, (_, i) => (
        <View key={i} style={[styles.point, { borderColor: c.miel }, i < niveau && { backgroundColor: c.miel }]} />
      ))}
    </View>
  );
}

/** Objectif choisi, ou « le tuteur choisit », avec les liens pour changer. */
export function BandeauObjectif({ objectif, nomCompetence, laisserLeTuteur }: { objectif: string | null; nomCompetence: Nom; laisserLeTuteur: () => void }) {
  const c = useCouleurs();
  const choisir = () => router.navigate("/progression");
  return (
    <View style={[styles.bandeau, { backgroundColor: objectif ? c.violetPale : c.papierFonce }]}>
      {objectif ? (
        <>
          <View style={styles.ligne}>
            <Text style={[styles.libelle, { color: c.violetFonce }]}>{E.BANDEAU_OBJECTIF}</Text>
            <Pastille texte={objectif} />
          </View>
          <Texte gras>{nomCompetence(objectif)}</Texte>
          <View style={styles.liens}>
            <Lien titre={E.BANDEAU_CHANGER} surAppui={choisir} />
            <Lien titre={E.BOUTON_LAISSER_TUTEUR} surAppui={laisserLeTuteur} />
          </View>
        </>
      ) : (
        <>
          <Text style={[styles.libelle, { color: c.encre }]}>{E.BANDEAU_TUTEUR}</Text>
          <Texte doux>{E.BANDEAU_TUTEUR_NOTE}</Texte>
          <Lien titre={E.BANDEAU_CHOISIR} surAppui={choisir} />
        </>
      )}
    </View>
  );
}

/** Énoncé de l'exercice (jamais les tests ni la solution). */
export function EnonceExercice({ exercice, nomCompetence, revoirCours }: { exercice: ExercicePublic; nomCompetence: Nom; revoirCours: () => void }) {
  const c = useCouleurs();
  return (
    <Carte>
      <View style={[styles.ligne, styles.entre]}>
        <Pastille texte={exercice.competence} />
        <Difficulte niveau={exercice.difficulte} />
      </View>
      <Text accessibilityRole="header" style={[styles.titre, { color: c.encre }]}>{nomCompetence(exercice.competence)}</Text>
      <Text style={{ color: c.encreDouce, fontFamily: POLICE_CODE, fontSize: 13 }}>{E.LIBELLE_EXERCICE.replace("{i}", exercice.id)}</Text>
      <Text selectable style={[styles.enonce, { color: c.encre }]}>{exercice.enonce}</Text>
      {exercice.prerequis_mobilises.length > 0 && (
        <Texte doux>{E.PREFIXE_MOBILISE}{exercice.prerequis_mobilises.map((id) => `${id} · ${nomCompetence(id)}`).join(", ")}</Texte>
      )}
      <Lien titre={BOUTON_REVOIR} surAppui={revoirCours} />
    </Carte>
  );
}

interface ProprietesPoste {
  code: string;
  surChangement: (code: string) => void;
  envoi: boolean;
  aResultat: boolean;
  enDetour: boolean;
  nonCompte: boolean;
  soumettre: () => void;
  suivant: () => void;
}

/** Éditeur, note du bac à sable, « Soumettre » et « Exercice suivant ». */
export function PosteTravail({ code, surChangement, envoi, aResultat, enDetour, nonCompte, soumettre, suivant }: ProprietesPoste) {
  const c = useCouleurs();
  return (
    <Carte>
      <View style={[styles.ligne, styles.entre]}>
        <Text style={{ color: c.encre, fontFamily: POLICE_CODE, fontWeight: "700" }}>{E.NOM_FICHIER}</Text>
      </View>
      <Texte doux>{E.NOTE_EDITEUR}</Texte>
      <EditeurCode valeur={code} surChangement={surChangement} lectureSeule={envoi} libelle={LIBELLE_EDITEUR} />
      <Texte doux>{E.NOTE_BAC_A_SABLE}</Texte>
      {!nonCompte && (
        <Bouton titre={envoi ? E.BOUTON_SOUMISSION_EN_COURS : E.BOUTON_SOUMETTRE} surAppui={soumettre} inactif={envoi || code.trim() === ""} />
      )}
      {aResultat && <Bouton titre={enDetour ? E.BOUTON_REVENIR_OBJECTIF : E.BOUTON_EXERCICE_SUIVANT} surAppui={suivant} secondaire />}
    </Carte>
  );
}

/** Objectif déclaré maîtrisé : choisir un nouvel objectif ou laisser le tuteur. */
export function ObjectifAtteint({ objectif, nomCompetence, laisserLeTuteur }: { objectif: string; nomCompetence: Nom; laisserLeTuteur: () => void }) {
  const c = useCouleurs();
  return (
    <Carte titre={E.TITRE_OBJECTIF_ATTEINT} accent={c.sauge}>
      <Texte>
        <Text style={{ fontWeight: "700" }}>{objectif} · {nomCompetence(objectif)}</Text>
        {E.TEXTE_OBJECTIF_ATTEINT}
      </Texte>
      <Bouton titre={E.BOUTON_NOUVEL_OBJECTIF} surAppui={() => router.navigate("/progression")} />
      <Bouton titre={E.BOUTON_LAISSER_TUTEUR} surAppui={laisserLeTuteur} secondaire />
    </Carte>
  );
}

const styles = StyleSheet.create({
  ligne: { flexDirection: "row", alignItems: "center", gap: 8 },
  entre: { justifyContent: "space-between" },
  liens: { flexDirection: "row", gap: 16, flexWrap: "wrap" },
  point: { width: 10, height: 10, borderRadius: 5, borderWidth: 2 },
  bandeau: { borderRadius: 16, padding: 14, gap: 6 },
  libelle: { fontSize: 13, fontWeight: "700", letterSpacing: 1, textTransform: "uppercase" },
  titre: { fontSize: 24, fontFamily: POLICE_TITRE },
  enonce: { fontSize: 17, lineHeight: 25 },
});
