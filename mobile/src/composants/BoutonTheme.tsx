/**
 * Bouton de la barre de titre qui bascule entre le thème clair et le thème sombre (THEME-2, 24/12/2026), comme le
 * bouton de l'en-tête du web (frontend/src/components/BoutonTheme.tsx, mêmes libellés). Visible aussi avant la
 * connexion.
 */
import { Pressable, Text } from "react-native";

import { themeOppose } from "../../../frontend/src/theme/theme";
import { PASSER_EN_CLAIR, PASSER_EN_SOMBRE } from "../../../frontend/src/textes/theme";
import { useCouleurs } from "../theme/couleurs";
import { choisirTheme, useTheme } from "../theme/choix";

export function BoutonTheme() {
  const c = useCouleurs();
  const theme = useTheme();
  const libelle = theme === "sombre" ? PASSER_EN_CLAIR : PASSER_EN_SOMBRE;
  return (
    <Pressable accessibilityRole="switch" accessibilityLabel={libelle} accessibilityState={{ checked: theme === "sombre" }}
               onPress={() => choisirTheme(themeOppose(theme))} hitSlop={8} style={{ paddingHorizontal: 8 }}>
      <Text style={{ color: c.violetFonce, fontSize: 20 }}>{theme === "sombre" ? "☀" : "☾"}</Text>
    </Pressable>
  );
}
