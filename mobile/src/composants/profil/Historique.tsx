/**
 * Historique des réponses et limites du démonstrateur dans le Profil du téléphone (MOBILE-3, 24/12/2026) : mêmes
 * textes et mêmes règles que le web (components/HistoriqueReponses.tsx, EncartLimites.tsx) : GET /historique en
 * lecture seule, filtre « À revoir », réponse repliée (énoncé et code), incidents marqués non comptés ; limites du
 * démonstrateur, plus celle propre au téléphone (LIMITE_HTTP).
 */
import { useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";

import { lireHistorique } from "../../../../frontend/src/api/tuteur";
import { dateHeure } from "../../../../frontend/src/format";
import { useAppel } from "../../../../frontend/src/hooks/useAppel";
import * as T from "../../../../frontend/src/textes/historique";
import { POINTS_LIMITES, RESUME_LIMITES, TITRE_LIMITES } from "../../../../frontend/src/textes/limites";
import type { ReponseHistorique } from "../../../../frontend/src/types/historique";
import { LIMITE_HTTP } from "../../textes/mobile";
import { POLICE_CODE, useCouleurs } from "../../theme/couleurs";
import { Carte, Chargement, MessageErreur, Texte } from "../base";

type Nom = (id: string) => string;

function Ligne({ r, nom }: { r: ReponseHistorique; nom: Nom }) {
  const c = useCouleurs();
  const [ouverte, setOuverte] = useState(false);
  const teinte = !r.comptee ? c.encreDouce : r.correct ? c.sauge : c.miel;
  return (
    <View style={[styles.ligne, { borderLeftColor: teinte, backgroundColor: c.papierFonce }]}>
      <Pressable accessibilityRole="button" accessibilityState={{ expanded: ouverte }} onPress={() => setOuverte((o) => !o)} style={styles.resume}>
        <Text style={{ color: teinte, fontWeight: "700" }}>{T.LIBELLES_VERDICT[r.statut_execution]}</Text>
        <Texte>{r.competence ? `${r.competence} · ${nom(r.competence)}` : r.exercice_id}</Texte>
        <Texte doux>
          {dateHeure(r.horodatage)} — {r.exercice_id}
          {r.origine !== r.exercice_id ? ` · ${T.MARQUE_VARIANTE.replace("{o}", r.origine)}` : ""}
          {r.correction_vue ? ` · ${T.MARQUE_CORRECTION_VUE}` : ""}
        </Texte>
      </Pressable>
      {ouverte && (
        <View style={styles.detail}>
          {r.enonce && (
            <>
              <Texte gras>{T.TITRE_ENONCE}</Texte>
              <Texte>{r.enonce}</Texte>
            </>
          )}
          <Texte gras>{T.TITRE_CODE}</Texte>
          <ScrollView horizontal>
            <Text selectable style={{ fontFamily: POLICE_CODE, fontSize: 13, color: c.encre }}>{r.code}</Text>
          </ScrollView>
        </View>
      )}
    </View>
  );
}

export function HistoriqueReponses({ apprenantId, nom, version }: { apprenantId: string; nom: Nom; version: number }) {
  const c = useCouleurs();
  const { chargement, donnees, erreur, relancer } = useAppel(() => lireHistorique(apprenantId), [apprenantId, version]);
  const [filtre, setFiltre] = useState<"tout" | "erreurs">("tout");

  let contenu;
  if (chargement && !donnees) contenu = <Chargement texte={T.CHARGEMENT_HISTORIQUE} />;
  else if (erreur || !donnees) contenu = <MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} />;
  else if (donnees.reponses.length === 0) contenu = <Texte>{T.AUCUNE_REPONSE}</Texte>;
  else {
    const { reponses, reponses_max } = donnees;
    const montrees = filtre === "erreurs" ? reponses.filter((r) => !r.correct) : reponses;
    const justes = reponses.filter((r) => r.correct).length;
    const comptees = reponses.filter((r) => r.comptee).length;
    contenu = (
      <>
        <View style={styles.filtres}>
          {(["tout", "erreurs"] as const).map((f) => (
            <Pressable key={f} accessibilityRole="button" accessibilityState={{ selected: filtre === f }} onPress={() => setFiltre(f)}
                       style={[styles.filtre, { borderColor: filtre === f ? c.violet : c.trait, backgroundColor: filtre === f ? c.violetPale : "transparent" }]}>
              <Text style={{ color: filtre === f ? c.violetFonce : c.encreDouce, fontWeight: "700" }}>{f === "tout" ? T.FILTRE_TOUT : T.FILTRE_ERREURS}</Text>
            </Pressable>
          ))}
        </View>
        <Texte doux>{T.RESUME_HISTORIQUE.replace("{n}", String(justes)).replace("{t}", String(comptees))}</Texte>
        {montrees.length === 0 ? <Texte>{T.AUCUNE_ERREUR}</Texte> : montrees.map((r, i) => <Ligne key={`${i}-${r.horodatage}-${r.exercice_id}`} r={r} nom={nom} />)}
        <Texte doux>
          {T.NOTE_NON_COMPTES}
          {reponses.length >= reponses_max ? ` ${T.NOTE_LIMITE.replace("{n}", String(reponses_max))}` : ""}
        </Texte>
      </>
    );
  }
  return (
    <Carte titre={T.TITRE_HISTORIQUE}>
      <Texte doux>{T.INTRO_HISTORIQUE}</Texte>
      {contenu}
    </Carte>
  );
}

/** Limites du démonstrateur (repliées), plus celle du téléphone. */
export function EncartLimites() {
  const c = useCouleurs();
  const [ouvert, setOuvert] = useState(false);
  return (
    <Carte accent={c.mielPale}>
      <Pressable accessibilityRole="button" accessibilityState={{ expanded: ouvert }} onPress={() => setOuvert((o) => !o)}>
        <Texte>
          <Text style={{ fontWeight: "700" }}>{ouvert ? "▾" : "▸"} {TITRE_LIMITES}.</Text> {RESUME_LIMITES}
        </Texte>
      </Pressable>
      {ouvert && [...POINTS_LIMITES, LIMITE_HTTP].map((point) => <Texte key={point} doux>• {point}</Texte>)}
    </Carte>
  );
}

const styles = StyleSheet.create({
  ligne: { borderLeftWidth: 4, borderRadius: 10, overflow: "hidden" },
  resume: { padding: 10, gap: 2 },
  detail: { paddingHorizontal: 10, paddingBottom: 10, gap: 4 },
  filtres: { flexDirection: "row", gap: 8 },
  filtre: { borderWidth: 1, borderRadius: 999, paddingHorizontal: 14, paddingVertical: 6 },
});
