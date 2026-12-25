/**
 * Assistant du téléphone ouvert par-dessus les onglets (MOBILE-3, 24/12/2026 ; ASSIST-2, 25/12/2026) : bouton
 * « Assistant » de la barre de titre, quand l'assistant n'est pas épinglé. « Épingler » (barre de titre de cet écran,
 * comme la punaise du web) le referme ici et le garde ouvert en bas des onglets (composants/AssistantEpingle.tsx),
 * avec la même question et la même réponse (session/assistant.tsx).
 */
import { Redirect, router, Stack } from "expo-router";
import { Pressable, Text } from "react-native";

import { BOUTON_EPINGLER } from "../../frontend/src/textes/aide";
import { Ecran } from "../src/composants/base";
import { Icone } from "../src/composants/Icone";
import { PanneauAide } from "../src/composants/PanneauAide";
import { useAssistant } from "../src/session/assistant";
import { useSession } from "../src/session/session";
import { AIDE_EPINGLER_MOBILE } from "../src/textes/mobile";
import { RAYONS, useCouleurs } from "../src/theme/couleurs";

export default function Assistant() {
  const c = useCouleurs();
  const { session } = useSession();
  const { changerEpingle } = useAssistant();
  if (!session) return <Redirect href="/connexion" />;

  const epingler = () => {
    changerEpingle(true);
    router.back();
  };

  return (
    <>
      <Stack.Screen options={{
        headerRight: () => (
          <Pressable accessibilityRole="button" accessibilityHint={AIDE_EPINGLER_MOBILE} onPress={epingler} hitSlop={8}
                     style={{ flexDirection: "row", alignItems: "center", gap: 4, paddingHorizontal: 10, paddingVertical: 6,
                              borderRadius: RAYONS.petit, backgroundColor: c.violetPale }}>
            <Icone nom="punaise" couleur={c.violetFonce} taille={14} />
            <Text style={{ color: c.violetFonce, fontWeight: "700" }}>{BOUTON_EPINGLER}</Text>
          </Pressable>
        ),
      }} />
      <Ecran>
        <PanneauAide apprenantId={session.pseudonyme} />
      </Ecran>
    </>
  );
}
