/**
 * Assistant épinglé du téléphone (ASSIST-2, 25/12/2026, demande du binôme) : comme l'assistant épinglé du web
 * (frontend/src/components/AssistantFlottant.tsx), il reste ouvert pendant qu'on travaille, d'un onglet à l'autre.
 * Faute de place pour deux colonnes, il occupe le bas de l'écran, juste au-dessus de la barre des onglets
 * (app/(onglets)/_layout.tsx) ; l'onglet affiché garde le reste. « Détacher » le rouvre par-dessus l'écran ; ✕ le
 * ferme, et le bouton Assistant de la barre de titre le rouvre ici tant qu'il reste épinglé.
 */
import { router } from "expo-router";
import { Pressable, ScrollView, StyleSheet, Text, useWindowDimensions, View } from "react-native";

import { BOUTON_DETACHER, BOUTON_FERMER_ASSISTANT, TITRE_AIDE } from "../../../frontend/src/textes/aide";
import { useAssistant } from "../session/assistant";
import { useSession } from "../session/session";
import { AIDE_DETACHER_MOBILE } from "../textes/mobile";
import { POLICE_TITRE, RAYONS, useCouleurs } from "../theme/couleurs";
import { Icone } from "./Icone";
import { PanneauAide } from "./PanneauAide";

/** Part de la hauteur de l'écran donnée au panneau épinglé. */
const PART_HAUTEUR = 0.42;

export function AssistantEpingle() {
  const c = useCouleurs();
  const { session } = useSession();
  const { epingle, ouvert, changerEpingle, changerOuvert } = useAssistant();
  const { height } = useWindowDimensions();
  if (!session || !epingle || !ouvert) return null;

  const detacher = () => {
    changerEpingle(false);
    router.push("/assistant");
  };

  return (
    <View style={[styles.panneau, { height: Math.round(height * PART_HAUTEUR), backgroundColor: c.papier, borderColor: c.trait }]}
          accessibilityLabel={TITRE_AIDE}>
      <View style={[styles.entete, { borderColor: c.trait }]}>
        <Icone nom="aide" couleur={c.violetFonce} taille={18} />
        <Text style={[styles.titre, { color: c.encre }]} numberOfLines={1}>{TITRE_AIDE}</Text>
        <Pressable accessibilityRole="button" accessibilityHint={AIDE_DETACHER_MOBILE} onPress={detacher} hitSlop={6}
                   style={[styles.commande, { backgroundColor: c.violetPale }]}>
          <Icone nom="punaise" couleur={c.violetFonce} taille={14} />
          <Text style={{ color: c.violetFonce, fontWeight: "700" }}>{BOUTON_DETACHER}</Text>
        </Pressable>
        <Pressable accessibilityRole="button" accessibilityLabel={BOUTON_FERMER_ASSISTANT} onPress={() => changerOuvert(false)}
                   hitSlop={8} style={styles.commande}>
          <Text style={{ color: c.encreDouce, fontSize: 18, fontWeight: "700" }}>✕</Text>
        </Pressable>
      </View>
      <ScrollView contentContainerStyle={styles.corps} keyboardShouldPersistTaps="handled">
        <PanneauAide apprenantId={session.pseudonyme} compact />
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  panneau: { borderTopWidth: 1, borderTopLeftRadius: RAYONS.carte, borderTopRightRadius: RAYONS.carte, overflow: "hidden" },
  entete: { flexDirection: "row", alignItems: "center", gap: 8, paddingHorizontal: 14, paddingVertical: 10, borderBottomWidth: 1 },
  titre: { flex: 1, fontFamily: POLICE_TITRE, fontSize: 16 },
  commande: { flexDirection: "row", alignItems: "center", gap: 4, paddingHorizontal: 10, paddingVertical: 6, borderRadius: RAYONS.petit },
  corps: { padding: 14, paddingBottom: 18 },
});
