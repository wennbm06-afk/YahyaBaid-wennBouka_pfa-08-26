/**
 * Composant EditeurCode : éditeur Python (Monaco, le moteur de l'éditeur de VS Code).
 *
 * Monaco est servi par l'application elle-même, et non chargé depuis un CDN (comportement par défaut de
 * @monaco-editor/react) : l'interface fonctionne sans accès à Internet et n'envoie rien à un service tiers.
 * Thème « carnet » : fond papier et couleurs de la charte, pour que l'éditeur fasse partie de la page.
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression » (12/12/2026).
 */
import Editor, { loader } from "@monaco-editor/react";
import * as monaco from "monaco-editor";
// Chemin conforme au champ « exports » de monaco-editor 0.58 (« ./* » → « ./esm/vs/*.js »).
import EditorWorker from "monaco-editor/editor/editor.worker?worker";

import { useTheme } from "../theme/theme";

// Python n'a besoin que du worker générique (coloration et édition ; aucune analyse côté navigateur).
window.MonacoEnvironment = { getWorker: () => new EditorWorker() };
loader.config({ monaco });

/** Noms des thèmes Monaco de l'interface : clair (« carnet ») et sombre (THEME-1). */
const THEME = "carnet";
const THEME_SOMBRE = "carnet-sombre";

/**
 * Déclare le thème « carnet » (idempotent : Monaco remplace un thème redéfini). Les couleurs reprennent les
 * variables de styles/theme.css ; Monaco exige des valeurs hexadécimales, d'où leur recopie ici.
 */
function declarerTheme(m: typeof monaco): void {
  m.editor.defineTheme(THEME, {
    base: "vs",
    inherit: true,
    rules: [
      { token: "keyword", foreground: "6a2aa8", fontStyle: "bold" },
      { token: "string", foreground: "3f7f62" },
      { token: "number", foreground: "6a5acd" },
      { token: "comment", foreground: "9a8f80", fontStyle: "italic" },
    ],
    colors: {
      "editor.background": "#fffdf8",
      "editor.lineHighlightBackground": "#fbf1e2",
      "editorLineNumber.foreground": "#c9bca8",
      "editorLineNumber.activeForeground": "#6a2aa8",
      "editorCursor.foreground": "#8a3fd1",
      "editor.selectionBackground": "#e6d6f7",
      "editorIndentGuide.background1": "#f0e6d6",
    },
  });
  // Jumeau sombre : mêmes rôles, valeurs reprises de styles/sombre.css.
  m.editor.defineTheme(THEME_SOMBRE, {
    base: "vs-dark",
    inherit: true,
    rules: [
      { token: "keyword", foreground: "c39af2", fontStyle: "bold" },
      { token: "string", foreground: "8fd3b0" },
      { token: "number", foreground: "b3a9f2" },
      { token: "comment", foreground: "8c8492", fontStyle: "italic" },
    ],
    colors: {
      "editor.background": "#1f1c24",
      "editor.lineHighlightBackground": "#2a2630",
      "editorLineNumber.foreground": "#5e5766",
      "editorLineNumber.activeForeground": "#c39af2",
      "editorCursor.foreground": "#c39af2",
      "editor.selectionBackground": "#3d3350",
      "editorIndentGuide.background1": "#34303a",
    },
  });
}

interface ProprietesEditeurCode {
  /** Code affiché. */
  valeur: string;
  /** Appelé à chaque modification, avec le nouveau code. */
  surChangement: (code: string) => void;
  /** Vrai pendant l'envoi d'une soumission : l'édition est suspendue. */
  lectureSeule?: boolean;
}

/** Éditeur de code Python contrôlé (la valeur est gardée par la page parente). */
export function EditeurCode({ valeur, surChangement, lectureSeule = false }: ProprietesEditeurCode) {
  const theme = useTheme();
  return (
    <div className="editeur" aria-label="Éditeur de code Python">
      <Editor
        height="340px"
        defaultLanguage="python"
        value={valeur}
        theme={theme === "sombre" ? THEME_SOMBRE : THEME}
        beforeMount={declarerTheme}
        onChange={(code) => surChangement(code ?? "")}
        options={{
          minimap: { enabled: false },
          fontSize: 15,
          fontFamily: "'Cascadia Code', 'JetBrains Mono', Consolas, 'Courier New', monospace",
          lineHeight: 24,
          padding: { top: 14, bottom: 14 },
          tabSize: 4, // indentation PEP 8
          insertSpaces: true,
          readOnly: lectureSeule,
          scrollBeyondLastLine: false,
          renderLineHighlight: "all",
          overviewRulerLanes: 0,
          scrollbar: { verticalScrollbarSize: 8, horizontalScrollbarSize: 8 },
        }}
      />
    </div>
  );
}
