// Configuration de Vite (serveur de développement et construction) de l'interface apprenant.
// Le port 5173 doit rester celui autorisé par le CORS du backend (backend/configs/demonstrateur.yaml).
// Tests (UI-5, 22/12/2026) : Vitest, fichiers src/**/*.test.ts ; « npm run tester ». L'adresse de l'API y est une
// adresse de test : aucun test n'appelle le vrai backend (fetch est simulé).
/// <reference types="vitest/config" />
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  server: { port: 5173, strictPort: true },
  // pool « threads » : avec le pool par défaut (processus séparés), Vitest 5 ne trouve pas son exécuteur sous Windows
  // sur ce poste (« Vitest failed to find the runner ») ; constaté le 22/12/2026. La même erreur revient si le terminal
  // est ouvert sur « c:\ » en minuscule (VS Code) : Vitest charge alors deux fois ses modules. Lancer depuis « C:\ ».
  test: { include: ["src/**/*.test.ts"], env: { VITE_URL_API: "http://api.test" }, pool: "threads" },
});
