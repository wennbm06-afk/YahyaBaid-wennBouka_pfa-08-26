/**
 * Bouton de l'en-tête qui bascule entre le thème clair et le thème sombre (THEME-1, 22/12/2026). Le choix est
 * gardé dans le stockage local (theme/theme.ts) ; visible aussi avant la connexion.
 */
import { appliquerTheme, themeOppose, useTheme } from "../theme/theme";
import { PASSER_EN_CLAIR, PASSER_EN_SOMBRE } from "../textes/theme";

export function BoutonTheme() {
  const theme = useTheme();
  const libelle = theme === "sombre" ? PASSER_EN_CLAIR : PASSER_EN_SOMBRE;
  return (
    <button type="button" className="bouton-theme" aria-label={libelle} title={libelle}
            aria-pressed={theme === "sombre"} onClick={() => appliquerTheme(themeOppose(theme), window.localStorage)}>
      <span aria-hidden="true">{theme === "sombre" ? "☀" : "☾"}</span>
    </button>
  );
}
