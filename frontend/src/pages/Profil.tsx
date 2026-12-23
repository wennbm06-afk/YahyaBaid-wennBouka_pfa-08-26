/**
 * Écran Profil (étape UI-3, 22/12/2026) : le compte, l'objectif, le mot de passe et la sécurité, à part du carnet.
 *
 * Données lues par l'API seulement : GET /moi (compte), GET /competences (nom de l'objectif), GET /etat (résumé).
 * Actions : choisir ou abandonner l'objectif (gardé dans le navigateur, session/objectif.ts), changer de mot de
 * passe (les autres sessions sont fermées par l'API), se déconnecter partout (ferme aussi cette session).
 * HISTO-1 (23/12/2026) : historique des réponses (GET /historique), sous la grille (components/HistoriqueReponses.tsx).
 */
import { type FormEvent, useState } from "react";
import { Link } from "react-router";

import { ErreurApi } from "../api/client";
import { changerMotDePasse, deconnecterPartout, lireProfil } from "../api/comptes";
import { lireEtat, lireReferentiel } from "../api/tuteur";
import { ChampMotDePasse } from "../components/ChampMotDePasse";
import { EncartLimites } from "../components/EncartLimites";
import { HistoriqueReponses } from "../components/HistoriqueReponses";
import { Chargement, MessageErreur } from "../components/Etat";
import { MOT_DE_PASSE_LONGUEUR_MIN } from "../config";
import { dateLongue } from "../format";
import { useAppel } from "../hooks/useAppel";
import { useSession } from "../session/session";
import {
  AIDE_MOT_DE_PASSE,
  BOUTON_CHANGER,
  BOUTON_CHANGER_EN_COURS,
  BOUTON_CHOISIR_OBJECTIF,
  BOUTON_DECONNEXION_PARTOUT,
  BOUTON_LAISSER_TUTEUR,
  ERREUR_ANCIEN,
  ERREUR_CONFIRMATION,
  ERREUR_MOT_DE_PASSE_COURT,
  ETIQUETTE_ANCIEN,
  ETIQUETTE_CONFIRMATION,
  ETIQUETTE_NOUVEAU,
  LIBELLE_MAITRISEES,
  LIBELLE_MEMBRE_DEPUIS,
  LIBELLE_REPONSES,
  LIBELLE_SESSIONS,
  LIEN_EXERCICE,
  LIEN_PROGRESSION,
  NOTE_SESSIONS,
  OBJECTIF_AUCUN,
  OBJECTIF_CHOISI,
  SUCCES_MOT_DE_PASSE,
  SURTITRE_PROFIL,
  TEXTE_SECURITE,
  TITRE_COMPTE,
  TITRE_MOT_DE_PASSE,
  TITRE_OBJECTIF,
  TITRE_PROFIL,
  TITRE_RACCOURCIS,
  TITRE_SECURITE,
} from "../textes/compte";

interface ProprietesProfil {
  apprenantId: string;
  objectif: string | null;
  choisirObjectif: (competence: string | null) => void;
}

/** Formulaire de changement de mot de passe. */
function ChangementMotDePasse({ surChangement }: { surChangement: () => void }) {
  const [ancien, setAncien] = useState("");
  const [nouveau, setNouveau] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [envoi, setEnvoi] = useState(false);
  const [message, setMessage] = useState<{ ok: boolean; texte: string } | null>(null);

  async function valider(e: FormEvent): Promise<void> {
    e.preventDefault();
    if (nouveau.length < MOT_DE_PASSE_LONGUEUR_MIN) return setMessage({ ok: false, texte: ERREUR_MOT_DE_PASSE_COURT });
    if (nouveau !== confirmation) return setMessage({ ok: false, texte: ERREUR_CONFIRMATION });
    setEnvoi(true);
    setMessage(null);
    try {
      await changerMotDePasse(ancien, nouveau);
      setMessage({ ok: true, texte: SUCCES_MOT_DE_PASSE });
      setAncien("");
      setNouveau("");
      setConfirmation("");
      surChangement();
    } catch (err) {
      const texte = err instanceof ErreurApi && err.code === 401 ? ERREUR_ANCIEN : err instanceof Error ? err.message : String(err);
      setMessage({ ok: false, texte });
    } finally {
      setEnvoi(false);
    }
  }

  return (
    <form className="profil-page__formulaire" onSubmit={valider} noValidate>
      <ChampMotDePasse id="profil-ancien" etiquette={ETIQUETTE_ANCIEN} valeur={ancien} surChangement={setAncien} autoComplete="current-password" desactive={envoi} />
      <ChampMotDePasse id="profil-nouveau" etiquette={ETIQUETTE_NOUVEAU} valeur={nouveau} surChangement={setNouveau} autoComplete="new-password" aide={AIDE_MOT_DE_PASSE} desactive={envoi} />
      <ChampMotDePasse id="profil-confirmation" etiquette={ETIQUETTE_CONFIRMATION} valeur={confirmation} surChangement={setConfirmation} autoComplete="new-password" desactive={envoi} />
      {message && (
        <p className={message.ok ? "succes-champ" : "erreur-champ"} role={message.ok ? "status" : "alert"}>
          {message.texte}
        </p>
      )}
      <button type="submit" disabled={envoi || ancien === "" || nouveau === ""}>
        {envoi ? BOUTON_CHANGER_EN_COURS : BOUTON_CHANGER}
      </button>
    </form>
  );
}

export function Profil({ apprenantId, objectif, choisirObjectif }: ProprietesProfil) {
  const { fermer } = useSession();
  const { chargement, donnees, erreur, relancer } = useAppel(
    () => Promise.all([lireProfil(), lireReferentiel(), lireEtat(apprenantId)]).then(([profil, referentiel, etat]) => ({ profil, referentiel, etat })),
    [apprenantId],
  );
  const [fermeture, setFermeture] = useState(false);

  if (chargement && !donnees) return <Chargement texte="Chargement de votre profil…" />;
  if (erreur || !donnees) return <MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} />;

  const { profil, referentiel, etat } = donnees;
  const nomCompetence = (id: string) => referentiel.competences.find((c) => c.id === id)?.nom ?? id;
  const noyau = referentiel.competences.filter((c) => c.noyau).length;

  async function toutFermer(): Promise<void> {
    setFermeture(true);
    try {
      await deconnecterPartout();
    } finally {
      await fermer();
    }
  }

  return (
    <div className="profil-page">
      <section className="progression__tete">
        <div>
          <p className="surtitre">{SURTITRE_PROFIL}</p>
          <h2 className="titre-affiche">{TITRE_PROFIL}</h2>
        </div>
      </section>

      <div className="profil-page__grille">
        <section className="carte profil-page__compte">
          <h3 className="carte__titre">{TITRE_COMPTE}</h3>
          <div className="profil-page__identite">
            <span className="profil__avatar profil__avatar--grand" aria-hidden="true">
              {profil.pseudonyme.charAt(0).toUpperCase()}
            </span>
            <div>
              <p className="profil-page__nom">{profil.pseudonyme}</p>
              <p className="note">
                {LIBELLE_MEMBRE_DEPUIS} {dateLongue(profil.cree_le)}
              </p>
            </div>
          </div>
          <dl className="profil-page__chiffres">
            <div>
              <dt>{LIBELLE_SESSIONS}</dt>
              <dd>{profil.sessions_actives}</dd>
            </div>
            <div>
              <dt>{LIBELLE_MAITRISEES}</dt>
              <dd>
                {etat.declarees_maitrisees.length} / {noyau}
              </dd>
            </div>
            <div>
              <dt>{LIBELLE_REPONSES}</dt>
              <dd>{etat.historique.length}</dd>
            </div>
          </dl>
          <p className="note">{NOTE_SESSIONS}</p>
        </section>

        <section className="carte">
          <h3 className="carte__titre">{TITRE_OBJECTIF}</h3>
          {objectif ? (
            <p>
              {OBJECTIF_CHOISI} <strong>{objectif} · {nomCompetence(objectif)}</strong>
            </p>
          ) : (
            <p>{OBJECTIF_AUCUN}</p>
          )}
          <div className="actions actions--gauche">
            <Link className="bouton secondaire" to="/progression">
              {BOUTON_CHOISIR_OBJECTIF}
            </Link>
            {objectif && (
              <button type="button" className="secondaire" onClick={() => choisirObjectif(null)}>
                {BOUTON_LAISSER_TUTEUR}
              </button>
            )}
          </div>
          <h3 className="carte__titre profil-page__sous-titre">{TITRE_RACCOURCIS}</h3>
          <div className="actions actions--gauche">
            <Link className="bouton" to="/exercice">
              {LIEN_EXERCICE}
            </Link>
            <Link className="bouton secondaire" to="/progression">
              {LIEN_PROGRESSION}
            </Link>
          </div>
        </section>

        <section className="carte">
          <h3 className="carte__titre">{TITRE_MOT_DE_PASSE}</h3>
          <ChangementMotDePasse surChangement={relancer} />
        </section>

        <section className="carte">
          <h3 className="carte__titre">{TITRE_SECURITE}</h3>
          <p>{TEXTE_SECURITE}</p>
          <button type="button" className="secondaire" onClick={toutFermer} disabled={fermeture}>
            {BOUTON_DECONNEXION_PARTOUT}
          </button>
        </section>
      </div>
      <HistoriqueReponses apprenantId={apprenantId} nomCompetence={nomCompetence} />
      {/* Limites du démonstrateur (B1) : ici depuis UI-6, plus en bas de chaque écran. */}
      <EncartLimites />
    </div>
  );
}
