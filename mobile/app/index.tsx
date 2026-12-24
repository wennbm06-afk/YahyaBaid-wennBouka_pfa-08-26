/** Aiguillage (MOBILE-1) : une session ouverte va à l'accueil, sinon à la connexion (comme App.tsx sur le web). */
import { Redirect } from "expo-router";

import { useSession } from "../src/session/session";

export default function Aiguillage() {
  const { session } = useSession();
  return <Redirect href={session ? "/accueil" : "/connexion"} />;
}
