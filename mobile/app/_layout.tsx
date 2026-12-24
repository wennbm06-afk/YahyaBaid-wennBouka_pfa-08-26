/**
 * Disposition de l'application mobile (MOBILE-1, 24/12/2026) : session, marges du téléphone, barre de titre aux
 * couleurs du thème. Écrans (expo-router, un fichier par écran dans app/) : index (aiguillage), connexion, accueil.
 */
import { Fraunces_600SemiBold, useFonts } from "@expo-google-fonts/fraunces";
import { Stack } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { SafeAreaProvider } from "react-native-safe-area-context";

import { FournisseurSession } from "../src/session/session";
import { TITRE_APPLICATION, TITRE_ECRAN_ACCUEIL } from "../src/textes/mobile";
import { useCouleurs } from "../src/theme/couleurs";

export default function Disposition() {
  const c = useCouleurs();
  // Police des titres (POLICE_TITRE) : l'application attend son chargement, local et bref ; en cas d'échec, elle
  // s'affiche quand même, les titres prenant alors la police du système.
  const [chargee, erreur] = useFonts({ Fraunces_600SemiBold });
  if (!chargee && !erreur) return null;
  return (
    <SafeAreaProvider>
      <FournisseurSession>
        <StatusBar style="auto" />
        <Stack
          screenOptions={{
            headerStyle: { backgroundColor: c.papier },
            headerTintColor: c.encre,
            headerShadowVisible: false,
            contentStyle: { backgroundColor: c.papier },
          }}
        >
          <Stack.Screen name="index" options={{ headerShown: false }} />
          <Stack.Screen name="connexion" options={{ title: TITRE_APPLICATION }} />
          <Stack.Screen name="accueil" options={{ title: TITRE_ECRAN_ACCUEIL, headerBackVisible: false }} />
        </Stack>
      </FournisseurSession>
    </SafeAreaProvider>
  );
}
