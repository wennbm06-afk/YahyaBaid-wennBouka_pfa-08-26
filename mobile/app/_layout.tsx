/**
 * Disposition de l'application mobile (MOBILE-1, 24/12/2026) : session, marges du téléphone, barre de titre aux
 * couleurs du thème. Écrans (expo-router, un fichier par écran dans app/) : index (aiguillage), connexion, les
 * onglets (dossier « (onglets) » : accueil, exercice, carte, profil ; MOBILE-2 et MOBILE-3) et l'assistant, ouvert
 * par-dessus les onglets. L'objectif choisi et l'exercice ouvert sont partagés par les onglets (contextes).
 */
import { Fraunces_600SemiBold, useFonts } from "@expo-google-fonts/fraunces";
import { Stack } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { SafeAreaProvider } from "react-native-safe-area-context";

import { FournisseurExercice } from "../../frontend/src/session/exerciceCourant";
import { TITRE_AIDE } from "../../frontend/src/textes/aide";
import { BoutonTheme } from "../src/composants/BoutonTheme";
import { FournisseurObjectif } from "../src/session/objectif";
import { FournisseurSession } from "../src/session/session";
import { TITRE_APPLICATION } from "../src/textes/mobile";
import { useCouleurs } from "../src/theme/couleurs";
import { useTheme } from "../src/theme/choix";

export default function Disposition() {
  const c = useCouleurs();
  const theme = useTheme();
  // Police des titres (POLICE_TITRE) : l'application attend son chargement, local et bref ; en cas d'échec, elle
  // s'affiche quand même, les titres prenant alors la police du système.
  const [chargee, erreur] = useFonts({ Fraunces_600SemiBold });
  if (!chargee && !erreur) return null;
  return (
    <SafeAreaProvider>
      <FournisseurSession>
        <FournisseurObjectif>
          <FournisseurExercice>
            <StatusBar style={theme === "sombre" ? "light" : "dark"} />
            <Stack
              screenOptions={{
                headerStyle: { backgroundColor: c.papier },
                headerTintColor: c.encre,
                headerShadowVisible: false,
                contentStyle: { backgroundColor: c.papier },
              }}
            >
              <Stack.Screen name="index" options={{ headerShown: false }} />
              <Stack.Screen name="connexion" options={{ title: TITRE_APPLICATION, headerRight: () => <BoutonTheme /> }} />
              <Stack.Screen name="(onglets)" options={{ headerShown: false }} />
              <Stack.Screen name="assistant" options={{ title: TITRE_AIDE, presentation: "modal" }} />
            </Stack>
          </FournisseurExercice>
        </FournisseurObjectif>
      </FournisseurSession>
    </SafeAreaProvider>
  );
}
