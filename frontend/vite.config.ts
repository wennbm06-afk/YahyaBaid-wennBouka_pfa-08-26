// Configuration de Vite (serveur de développement et construction) de l'interface apprenant.
// Le port 5173 doit rester celui autorisé par le CORS du backend (backend/configs/demonstrateur.yaml).
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  server: { port: 5173, strictPort: true },
});
