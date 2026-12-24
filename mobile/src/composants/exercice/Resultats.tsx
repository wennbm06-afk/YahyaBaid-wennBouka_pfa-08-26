/**
 * Bas de l'écran d'exercice, sur téléphone (MOBILE-2, 24/12/2026) : résultat d'une soumission (estimation BKT
 * avant -> après, barre animée, seuil), incident de correction (réponse non jugée, « Renvoyer ») et « Compétence
 * bouclée ». Mêmes textes et mêmes règles que le web (frontend/src/components : ResultatSoumission,
 * IncidentSoumission, CompetenceTerminee).
 */
import { router } from "expo-router";
import { useEffect, useRef } from "react";
import { Animated, StyleSheet, Text, View } from "react-native";

import { lireEtat } from "../../../../frontend/src/api/tuteur";
import { LIBELLES_STATUT, pourcentage } from "../../../../frontend/src/format";
import { useAppel } from "../../../../frontend/src/hooks/useAppel";
import * as E from "../../../../frontend/src/textes/exercice";
import * as P from "../../../../frontend/src/textes/parcours";
import type { EtatMaitrise, IncidentPublic, ResultatInteraction, Verdict } from "../../../../frontend/src/types/api";
import { useCouleurs } from "../../theme/couleurs";
import { Bouton, Carte, Lien, Texte } from "../base";
import { Icone } from "../Icone";

interface ProprietesResultat {
  resultat: ResultatInteraction & { maitrise: EtatMaitrise; correct: boolean };
  maitriseAvant: number;
  seuil: number;
  nomCompetence: string;
}

/** Réponse jugée : verdict et évolution de l'estimation de la compétence. */
export function ResultatSoumission({ resultat, maitriseAvant, seuil, nomCompetence }: ProprietesResultat) {
  const c = useCouleurs();
  const m = resultat.maitrise;
  const apres = m.l_prior_suivant;
  const largeur = useRef(new Animated.Value(maitriseAvant)).current;
  useEffect(() => {
    Animated.timing(largeur, { toValue: apres, duration: 700, useNativeDriver: false }).start();
  }, [apres, largeur]);
  const teinte = resultat.correct ? c.sauge : c.miel;
  return (
    <Carte accent={teinte}>
      <View style={styles.ligne} accessibilityLiveRegion="polite">
        <Text style={[styles.icone, { backgroundColor: resultat.correct ? c.saugePale : c.mielPale, color: teinte }]}>
          {resultat.correct ? "✓" : "↻"}
        </Text>
        <Text style={[styles.titre, { color: c.encre }]}>{resultat.correct ? E.TITRE_REUSSI : E.TITRE_PAS_ENCORE}</Text>
      </View>
      <Texte>{LIBELLES_STATUT[resultat.statut_execution]}.{!resultat.correct && E.CONSEIL_ECHEC}</Texte>
      <Texte doux>{E.LIBELLE_CONNAISSANCE.replace("{c}", `${m.competence_id} · ${nomCompetence}`)}</Texte>
      <Texte>{pourcentage(maitriseAvant)} → <Text style={{ fontWeight: "700" }}>{pourcentage(apres)}</Text></Texte>
      <View style={[styles.piste, { backgroundColor: c.papierFonce }]}
            accessibilityRole="progressbar" accessibilityValue={{ min: 0, max: 100, now: Math.round(apres * 100) }}>
        <Animated.View style={[styles.remplissage, {
          backgroundColor: apres >= maitriseAvant ? c.sauge : c.miel,
          width: largeur.interpolate({ inputRange: [0, 1], outputRange: ["0%", "100%"] }),
        }]} />
        <View style={[styles.seuil, { left: `${seuil * 100}%`, backgroundColor: c.encre }]} />
      </View>
      {[
        [E.LIBELLE_PREVISION, pourcentage(m.p_predite)],
        [E.LIBELLE_ESTIMATION_APRES, pourcentage(apres)],
        [E.LIBELLE_DECISION.replace("{s}", pourcentage(seuil)), resultat.declaree_maitrisee ? E.DECISION_OUI : E.DECISION_NON],
      ].map(([libelle, valeur]) => (
        <View key={libelle} style={[styles.ligne, styles.entre]}>
          <View style={styles.flexible}><Texte doux>{libelle}</Texte></View>
          <Texte gras>{valeur}</Texte>
        </View>
      ))}
      {resultat.statut_execution === "timeout" && <Texte doux>{E.NOTE_TEMPS_DEPASSE}</Texte>}
    </Carte>
  );
}

interface ProprietesIncident {
  verdict: Extract<Verdict, "erreur_correcteur" | "incident_technique">;
  incident: IncidentPublic;
  renvoyer?: () => void;
  envoi: boolean;
}

/** Réponse non jugée (incident) : l'estimation ne bouge pas ; la même réponse peut être renvoyée. */
export function IncidentSoumission({ verdict, incident, renvoyer, envoi }: ProprietesIncident) {
  const c = useCouleurs();
  const heure = new Date(incident.horodatage).toLocaleTimeString("fr-FR");
  return (
    <Carte titre={E.TITRE_NON_JUGEE} accent={c.lavande}>
      <Texte>{E.TEXTE_INCIDENT.replace("{t}", LIBELLES_STATUT[verdict]).replace("{n}", String(incident.incident_id)).replace("{h}", heure)}</Texte>
      {verdict === "erreur_correcteur" && <Texte doux>{E.NOTE_ERREUR_CORRECTEUR}</Texte>}
      {incident.rejouable && renvoyer && (
        <Bouton titre={envoi ? E.BOUTON_SOUMISSION_EN_COURS : E.BOUTON_RENVOYER} surAppui={renvoyer} inactif={envoi} secondaire />
      )}
    </Carte>
  );
}

/** Tous les exercices de la compétence réussis : on le dit (GET /etat, avancement). */
export function CompetenceTerminee({ apprenantId, competence, nomCompetence }: { apprenantId: string; competence: string; nomCompetence: (id: string) => string }) {
  const c = useCouleurs();
  const { donnees } = useAppel(() => lireEtat(apprenantId), [apprenantId, competence]);
  const a = donnees?.avancement?.[competence];
  if (!donnees || !a || a.total === 0 || a.valides < a.total) return null;
  const maitrisee = donnees.declarees_maitrisees.includes(competence);
  return (
    <Carte accent={c.miel}>
      <View style={styles.ligne}>
        <Icone nom="etoile" couleur={c.miel} taille={28} />
        <Text style={[styles.titre, { color: c.encre }]}>{P.TITRE_TERMINEE}</Text>
      </View>
      <Texte>
        {P.TEXTE_TERMINEE.replace("{t}", String(a.total)).replace("{c}", `${competence} · ${nomCompetence(competence)}`)}{" "}
        {maitrisee ? P.TEXTE_TERMINEE_MAITRISEE : P.TEXTE_TERMINEE_ESTIMATION}
      </Texte>
      <Texte doux>{P.TEXTE_TERMINEE_SUITE}</Texte>
      <Lien titre={P.LIEN_TERMINEE_CARTE} surAppui={() => router.navigate("/progression")} />
    </Carte>
  );
}

const styles = StyleSheet.create({
  ligne: { flexDirection: "row", alignItems: "center", gap: 10 },
  entre: { justifyContent: "space-between" },
  flexible: { flex: 1 },
  icone: { width: 34, height: 34, borderRadius: 17, textAlign: "center", lineHeight: 34, fontSize: 18, fontWeight: "700", overflow: "hidden" },
  titre: { fontSize: 19, fontWeight: "700", flexShrink: 1 },
  piste: { height: 14, borderRadius: 7, overflow: "hidden", justifyContent: "center" },
  remplissage: { height: "100%", borderRadius: 7 },
  seuil: { position: "absolute", top: 0, bottom: 0, width: 2 },
});
