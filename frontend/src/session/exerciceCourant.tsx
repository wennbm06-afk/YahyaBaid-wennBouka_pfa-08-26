/**
 * Exercice ouvert à l'écran (étape UI-4, 22/12/2026) : partagé entre l'écran d'exercice, qui le déclare, et
 * l'assistant flottant, qui le joint à ses questions (POST /aide, champ exercice_id). Hors de l'écran d'exercice,
 * aucun exercice n'est ouvert (null) et l'assistant répond quand même.
 */
import { createContext, type ReactNode, useContext, useEffect, useMemo, useState } from "react";

interface ValeurExercice {
  exerciceId: string | null;
  declarer: (id: string | null) => void;
}

const ContexteExercice = createContext<ValeurExercice | null>(null);

/** Fournit l'exercice ouvert à toute l'application. */
export function FournisseurExercice({ children }: { children: ReactNode }) {
  const [exerciceId, declarer] = useState<string | null>(null);
  const valeur = useMemo(() => ({ exerciceId, declarer }), [exerciceId]);
  return <ContexteExercice.Provider value={valeur}>{children}</ContexteExercice.Provider>;
}

function useContexte(): ValeurExercice {
  const valeur = useContext(ContexteExercice);
  if (!valeur) throw new Error("à utiliser sous FournisseurExercice");
  return valeur;
}

/** Exercice ouvert, ou null. */
export function useExerciceCourant(): string | null {
  return useContexte().exerciceId;
}

/** Déclare l'exercice affiché tant que l'écran qui appelle ce hook est monté. */
export function useDeclarerExercice(id: string | null): void {
  const { declarer } = useContexte();
  useEffect(() => {
    declarer(id);
    return () => declarer(null);
  }, [id, declarer]);
}
