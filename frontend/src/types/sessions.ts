/**
 * Type de GET /moi/sessions (SESSIONS-1, 23/12/2026) : miroir de SessionVisiblePublique
 * (backend/src/pfa08/api/contrats_comptes.py). Ni jeton ni empreinte : l'identifiant ne sert qu'à fermer la session.
 */

/** Une session ouverte du compte connecté. */
export interface SessionVisible {
  identifiant: string;
  /** « navigateur · système » ; null si inconnu (session ouverte avant le 23/12/2026). */
  appareil: string | null;
  cree_le: string;
  /** Dernière activité connue, à quelques minutes près. */
  vue_le: string | null;
  expire_le: string;
  /** Vrai pour la session de ce navigateur. */
  actuelle: boolean;
}
