/**
 * Pictogramme de l'application mobile (MOBILE-2, 24/12/2026) : mêmes tracés que le web (frontend/src/icones/
 * traces.ts), dessinés par react-native-svg dans la couleur demandée. Décoratif : ignoré des lecteurs d'écran.
 */
import type { ColorValue } from "react-native";
import Svg, { Circle, Path } from "react-native-svg";

import { type NomIcone, TRACES } from "../../../frontend/src/icones/traces";

export function Icone({ nom, couleur, taille = 24 }: { nom: NomIcone; couleur: ColorValue; taille?: number }) {
  const trace = TRACES[nom];
  return (
    <Svg width={taille} height={taille} viewBox="0 0 24 24" fill="none" stroke={couleur} strokeWidth={1.8}
         strokeLinecap="round" strokeLinejoin="round" accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
      {trace.chemins.map((d) => <Path key={d} d={d} />)}
      {trace.cercles?.map((k) => <Circle key={`${k.cx}-${k.cy}`} cx={k.cx} cy={k.cy} r={k.r} />)}
    </Svg>
  );
}
