/**
 * Accueil de l'apprenant connecté, page « /accueil » (ACCUEIL-2, 23/12/2026, demande du binôme : « la page d'accueil
 * ne doit pas apparaître que lors d'une nouvelle connexion »). On y arrive après chaque connexion, et par le menu.
 *
 * * Première visite (marque posée à l'inscription, session/bienvenue.ts) : « Bienvenue », mode d'emploi ouvert.
 * * Ensuite : « Bonjour » ou « Bonsoir », mode d'emploi replié.
 * Cartes : prochain défi (aperçu de la recommandation, rien d'enregistré) avec sa raison en mots ; parcours
 * (compétences déclarées maîtrisées, travaillées, réponses justes, avancement de la compétence en cours) ; dernière
 * réponse (GET /historique) ; conseil du jour. Remplace l'écran /bienvenue d'ACCUEIL-1, montré une seule fois.
 */
import { useEffect, useState } from "react";
import { Link } from "react-router";

import { conseilDuJour, salutation } from "../accueil/accueil";
import { lireApercuRecommandation, lireEtat, lireHistorique, lireReferentiel } from "../api/tuteur";
import { Chargement, MessageErreur } from "../components/Etat";
import { IconeVitrine } from "../components/IconeVitrine";
import { ilYa, pourcentage } from "../format";
import { useAppel } from "../hooks/useAppel";
import { motivation } from "../justification/motivation";
import { bienvenueAVoir, bienvenueVue } from "../session/bienvenue";
import * as A from "../textes/accueil";
import { CHAPO_BIENVENUE, ETAPES_BIENVENUE, TITRE_BIENVENUE, TITRE_ETAPES } from "../textes/bienvenue";
import { LIBELLES_VERDICT } from "../textes/historique";

async function charger(apprenantId: string, objectif: string | null) {
  const [referentiel, etat, recommandation, historique] = await Promise.all([
    lireReferentiel(),
    lireEtat(apprenantId),
    lireApercuRecommandation(apprenantId, objectif), // aperçu : rien n'est enregistré
    lireHistorique(apprenantId),
  ]);
  return { referentiel, etat, recommandation, historique };
}

interface Props {
  apprenantId: string;
  objectif: string | null;
}

/** Mode d'emploi en quatre étapes (ouvert à la première visite). */
function ModeEmploi({ ouvert }: { ouvert: boolean }) {
  return (
    <details className="carte accueil-eleve__mode-emploi" open={ouvert}>
      <summary>{ouvert ? TITRE_ETAPES : A.RESUME_MODE_EMPLOI}</summary>
      <ol className="bienvenue__liste">
        {ETAPES_BIENVENUE.map((etape, i) => (
          <li key={etape.titre} className="bienvenue__etape">
            <span className="bienvenue__numero" aria-hidden="true">
              {i + 1}
            </span>
            <div>
              <p className="bienvenue__titre-etape">{etape.titre}</p>
              <p className="bienvenue__texte">{etape.texte}</p>
            </div>
          </li>
        ))}
      </ol>
    </details>
  );
}

export function AccueilApprenant({ apprenantId, objectif }: Props) {
  // Lue une fois au montage, avant d'être effacée : la première visite le reste pendant tout l'affichage.
  const [premiere] = useState(() => bienvenueAVoir(window.localStorage, apprenantId));
  useEffect(() => bienvenueVue(window.localStorage, apprenantId), [apprenantId]);
  const { chargement, donnees, erreur, relancer } = useAppel(() => charger(apprenantId, objectif), [apprenantId, objectif]);

  const titre = premiere ? TITRE_BIENVENUE.replace("{p}", apprenantId) : salutation(apprenantId, new Date().getHours());
  const entete = (
    <header className="accueil-eleve__entete">
      <p className="surtitre">{premiere ? A.SURTITRE_PREMIERE : A.SURTITRE_ACCUEIL}</p>
      <h2 className="titre-affiche">{titre}</h2>
      <p className="accueil-eleve__chapo">{premiere ? CHAPO_BIENVENUE : A.CHAPO_RETOUR}</p>
    </header>
  );
  if (chargement && !donnees) return <>{entete}<Chargement texte="Ouverture de votre carnet…" /></>;
  if (erreur || !donnees) return <>{entete}<MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} /></>;

  const { referentiel, etat, recommandation, historique } = donnees;
  const nom = (id: string) => referentiel.competences.find((c) => c.id === id)?.nom ?? id;
  const noyau = referentiel.competences.filter((c) => c.noyau);
  const declarees = noyau.filter((c) => etat.declarees_maitrisees.includes(c.id)).length;
  const travaillees = noyau.filter((c) => c.id in etat.maitrise).length;
  const justes = etat.historique.filter(([, ok]) => ok).length;
  const visee = recommandation.statut === "ok" ? recommandation.justification.competence ?? null : null;
  const avancement = visee ? etat.avancement?.[visee] : undefined;
  const motif = recommandation.statut === "ok" ? motivation(recommandation, nom, etat.maitrise) : null;
  const derniere = historique.reponses[0];
  const messageStatut = { termine: A.DEFI_TERMINE, objectif_atteint: A.DEFI_OBJECTIF_ATTEINT, aucun_candidat: A.DEFI_AUCUN };

  return (
    <div className="accueil-eleve">
      {entete}
      {premiere && <ModeEmploi ouvert />}

      <div className="accueil-eleve__grille">
        <section className="carte accueil-eleve__defi">
          <span className="accueil-eleve__pictogramme"><IconeVitrine nom="defi" /></span>
          <h3 className="carte__titre">{A.TITRE_DEFI}</h3>
          {objectif && <p className="note">{A.DEFI_OBJECTIF.replace("{o}", `${objectif} · ${nom(objectif)}`)}</p>}
          {recommandation.statut === "ok" && visee ? (
            <>
              <p className="accueil-eleve__competence">
                <span className="pastille">{visee}</span> {nom(visee)}
              </p>
              {motif?.accroche && <p className="accueil-eleve__accroche">{motif.accroche}</p>}
              {motif?.phrases[0] && <p>{motif.phrases[0]}</p>}
            </>
          ) : (
            <p>{recommandation.statut !== "ok" ? messageStatut[recommandation.statut] : A.DEFI_AUCUN}</p>
          )}
          <div className="actions actions--gauche">
            {recommandation.statut === "ok" && (
              <Link className="bouton" to="/exercice">{A.BOUTON_RELEVER}</Link>
            )}
            <Link className="bouton secondaire" to="/progression">{A.BOUTON_CARTE}</Link>
          </div>
        </section>

        <section className="carte accueil-eleve__parcours">
          <span className="accueil-eleve__pictogramme accueil-eleve__pictogramme--sauge"><IconeVitrine nom="carte" /></span>
          <h3 className="carte__titre">{A.TITRE_PARCOURS}</h3>
          <dl className="accueil-eleve__chiffres">
            <div><dt>{A.LIBELLE_MAITRISEES}</dt><dd>{declarees} / {noyau.length}</dd></div>
            <div><dt>{A.LIBELLE_TRAVAILLEES}</dt><dd>{travaillees}</dd></div>
            <div><dt>{A.LIBELLE_JUSTES}</dt><dd>{etat.historique.length ? pourcentage(justes / etat.historique.length) : "—"}</dd></div>
          </dl>
          {visee && avancement && (
            <div className="accueil-eleve__avancement">
              <p className="note">
                {A.AVANCEMENT_EN_COURS.replace("{c}", `${visee} · ${nom(visee)}`).replace("{v}", String(avancement.valides)).replace("{t}", String(avancement.total))}
              </p>
              <div className="accueil-eleve__barre" role="presentation">
                <span style={{ width: `${(100 * avancement.valides) / Math.max(avancement.total, 1)}%` }} />
              </div>
            </div>
          )}
          <Link to="/progression">{A.LIEN_CARTE}</Link>
        </section>

        <section className="carte accueil-eleve__derniere">
          <span className="accueil-eleve__pictogramme accueil-eleve__pictogramme--miel"><IconeVitrine nom="historique" /></span>
          <h3 className="carte__titre">{A.TITRE_DERNIERE}</h3>
          {derniere ? (
            <>
              <p>
                <span className={`historique__verdict historique__verdict--${!derniere.comptee ? "incident" : derniere.correct ? "juste" : "faux"}`}>
                  {LIBELLES_VERDICT[derniere.statut_execution]}
                </span>{" "}
                {derniere.competence ? `${derniere.competence} · ${nom(derniere.competence)}` : derniere.exercice_id}
              </p>
              <p className="note">{ilYa(derniere.horodatage)}</p>
              <Link to="/profil#historique-titre">{A.LIEN_HISTORIQUE}</Link>
            </>
          ) : (
            <p className="note">{A.AUCUNE_REPONSE}</p>
          )}
        </section>

        <section className="carte accueil-eleve__conseil">
          <span className="accueil-eleve__pictogramme accueil-eleve__pictogramme--lavande"><IconeVitrine nom="conseil" /></span>
          <h3 className="carte__titre">{A.TITRE_CONSEIL}</h3>
          <p>{conseilDuJour(new Date())}</p>
        </section>
      </div>

      {!premiere && <ModeEmploi ouvert={false} />}
    </div>
  );
}
