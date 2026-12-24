/**
 * Stockage de l'application mobile (MOBILE-1, 24/12/2026) : le trousseau chiffré du téléphone (expo-secure-store),
 * présenté avec la forme du stockage local du web (getItem, setItem, removeItem). Ainsi les règles de première visite
 * du web (frontend/src/session/bienvenue.ts) sont reprises telles quelles, et le jeton de session n'est jamais écrit
 * en clair. Clés : lettres, chiffres, « . », « - » et « _ » seulement (règle du trousseau ; les clés de
 * frontend/src/reglages.ts et les pseudonymes la respectent).
 */
import * as SecureStore from "expo-secure-store";

import type { StockageBienvenue } from "../../../frontend/src/session/bienvenue";

export const trousseau: StockageBienvenue = {
  getItem: (cle) => SecureStore.getItem(cle),
  setItem: (cle, valeur) => SecureStore.setItem(cle, valeur),
  // Effacement asynchrone (pas de version synchrone) : une lecture immédiate pourrait encore voir la valeur, ce qui
  // n'arrive pas ici (les marques effacées ne sont relues qu'à l'écran suivant).
  removeItem: (cle) => {
    void SecureStore.deleteItemAsync(cle);
  },
};
