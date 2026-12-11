/**
 * Composant EditeurCode : éditeur Python (Monaco, le moteur de l'éditeur de VS Code).
 *
 * Monaco est servi par l'application elle-même, et non chargé depuis un CDN (comportement par défaut de
 * @monaco-editor/react) : l'interface fonctionne sans accès à Internet et n'envoie rien à un service tiers.
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */
import Editor, { loader } from "@monaco-editor/react";
import * as monaco from "monaco-editor";
// Chemin conforme au champ « exports » de monaco-editor 0.58 (« ./* » → « ./esm/vs/*.js »).
import EditorWorker from "monaco-editor/editor/editor.worker?worker";

// Python n'a besoin que du worker générique (coloration et édition ; aucune analyse côté navigateur).
window.MonacoEnvironment = { getWorker: () => new EditorWorker() };
loader.config({ monaco });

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
  return (
    <div className="editeur" aria-label="Éditeur de code Python">
      <Editor
        height="320px"
        defaultLanguage="python"
        value={valeur}
        onChange={(code) => surChangement(code ?? "")}
        options={{
          minimap: { enabled: false },
          fontSize: 14,
          tabSize: 4, // indentation PEP 8
          insertSpaces: true,
          readOnly: lectureSeule,
          scrollBeyondLastLine: false,
        }}
      />
    </div>
  );
}
