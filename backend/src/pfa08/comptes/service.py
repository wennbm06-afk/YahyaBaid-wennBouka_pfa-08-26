"""Service des comptes : inscription, connexion, sessions, profil (étape UI-1, 22/12/2026).

Règles (valeurs dans configs/demonstrateur.yaml, section comptes) :
  * pseudonyme : même forme que l'identifiant d'apprenant de l'interface (lettres sans accent, chiffres, - et _),
    unique à la casse près ; refusé aussi s'il a déjà un historique d'apprenant SANS compte (sinon, le premier qui
    s'inscrirait sous ce nom recevrait la progression d'un autre) ;
  * mot de passe : longueur minimale et maximale ; jamais conservé en clair (mots_de_passe.py) ;
  * session : jeton aléatoire, valable `duree_session_h` heures ; déconnexion = suppression de la session ;
  * tentatives : après `essais_max` échecs de connexion d'affilée sur un pseudonyme, connexion refusée pendant
    `blocage_s` secondes (compteur en mémoire du processus, remis à zéro par une connexion réussie). Le message
    d'échec ne dit pas si c'est le pseudonyme ou le mot de passe qui est faux.
Aucune donnée personnelle n'est demandée : un pseudonyme et un mot de passe seulement.
SESSIONS-1 (23/12/2026) : chaque session garde un libellé d'appareil et sa dernière activité (mise à jour au plus
toutes les `activite_pas_s` secondes, pour ne pas écrire en base à chaque requête) ; le titulaire voit ses sessions
ouvertes, ferme l'une d'elles ou toutes les autres (comptes/sessions.py).
"""
from __future__ import annotations

import re
import threading
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Callable

from pfa08.comptes import mots_de_passe
from pfa08.comptes.depot import Compte, DepotComptes, SessionStockee
from pfa08.comptes.sessions import SessionVisible, identifiant_public


class ErreurCompte(Exception):
    """Base des refus du service des comptes (traduits en codes HTTP par api/routes/comptes.py)."""


class PseudonymeInvalide(ErreurCompte):
    pass


class PseudonymePris(ErreurCompte):
    pass


class MotDePasseInvalide(ErreurCompte):
    pass


class IdentifiantsInvalides(ErreurCompte):
    pass


class TropDeTentatives(ErreurCompte):
    def __init__(self, attente_s: int):
        super().__init__(f"trop de tentatives : réessayer dans {attente_s} s")
        self.attente_s = attente_s


@dataclass(frozen=True)
class SessionOuverte:
    pseudonyme: str
    jeton: str              # montré une seule fois au client
    expire_le: datetime


@dataclass(frozen=True)
class Profil:
    pseudonyme: str
    cree_le: datetime
    sessions_actives: int


def _maintenant() -> datetime:
    return datetime.now(timezone.utc)


class ServiceComptes:
    """Règles des comptes au-dessus d'un dépôt (mémoire ou PostgreSQL)."""

    def __init__(self, depot: DepotComptes, config: dict, deja_utilise: Callable[[str], bool] = lambda _: False,
                 horloge: Callable[[], datetime] = _maintenant):
        self.depot, self.config, self.deja_utilise, self.horloge = depot, config, deja_utilise, horloge
        self.motif = re.compile(config["motif_pseudonyme"])
        self._echecs: dict[str, tuple[int, datetime]] = {}     # pseudonyme (minuscules) -> (échecs, dernier échec)
        self._verrou = threading.Lock()

    # ---------- règles de saisie
    def _controler_pseudonyme(self, pseudonyme: str) -> None:
        if not self.motif.fullmatch(pseudonyme):
            raise PseudonymeInvalide("pseudonyme invalide : 3 à 32 caractères, lettres sans accent, chiffres, - ou _")

    def _controler_mot_de_passe(self, mot_de_passe: str) -> None:
        mini, maxi = self.config["mot_de_passe_longueur_min"], self.config["mot_de_passe_longueur_max"]
        if not mini <= len(mot_de_passe) <= maxi:
            raise MotDePasseInvalide(f"mot de passe de {mini} à {maxi} caractères")

    # ---------- sessions
    def _ouvrir(self, pseudonyme: str, appareil: str | None) -> SessionOuverte:
        maintenant = self.horloge()
        jeton = mots_de_passe.nouveau_jeton()
        expire = maintenant + timedelta(hours=self.config["duree_session_h"])
        self.depot.ajouter_session(mots_de_passe.empreinte_jeton(jeton),
                                   SessionStockee(pseudonyme, maintenant, expire, appareil, maintenant))
        return SessionOuverte(pseudonyme, jeton, expire)

    def pseudonyme_de(self, jeton: str) -> str | None:
        """Pseudonyme de la session ouverte par ce jeton ; None si le jeton est inconnu ou expiré (session effacée)."""
        empreinte = mots_de_passe.empreinte_jeton(jeton)
        session = self.depot.session(empreinte)
        if session is None:
            return None
        maintenant = self.horloge()
        if session.expire_le <= maintenant:
            self.depot.supprimer_session(empreinte)
            return None
        if session.vue_le is None or (maintenant - session.vue_le).total_seconds() >= self.config["activite_pas_s"]:
            self.depot.marquer_vue(empreinte, maintenant)
        return session.pseudonyme

    def est_compte(self, pseudonyme: str) -> bool:
        """Vrai si un compte porte ce pseudonyme (à la casse près) : ses données exigent alors sa session."""
        return self.depot.compte(pseudonyme) is not None

    # ---------- actions
    def inscrire(self, pseudonyme: str, mot_de_passe: str, appareil: str | None = None) -> SessionOuverte:
        """Crée le compte et ouvre sa première session. Lève PseudonymeInvalide, MotDePasseInvalide, PseudonymePris."""
        self._controler_pseudonyme(pseudonyme)
        self._controler_mot_de_passe(mot_de_passe)
        if self.deja_utilise(pseudonyme):
            raise PseudonymePris("pseudonyme déjà utilisé")
        compte = Compte(pseudonyme, mots_de_passe.hacher(mot_de_passe, self.config["scrypt"]), self.horloge())
        if not self.depot.creer_compte(compte):
            raise PseudonymePris("pseudonyme déjà utilisé")
        return self._ouvrir(pseudonyme, appareil)

    def connecter(self, pseudonyme: str, mot_de_passe: str, appareil: str | None = None) -> SessionOuverte:
        """Ouvre une session. Lève IdentifiantsInvalides (sans dire lequel) ou TropDeTentatives."""
        cle = pseudonyme.casefold()
        self._controler_blocage(cle)
        compte = self.depot.compte(pseudonyme)
        if compte is None or not mots_de_passe.verifier(mot_de_passe, compte.hache):
            self._noter_echec(cle)
            raise IdentifiantsInvalides("pseudonyme ou mot de passe incorrect")
        with self._verrou:
            self._echecs.pop(cle, None)
        return self._ouvrir(compte.pseudonyme, appareil)

    def deconnecter(self, jeton: str) -> None:
        self.depot.supprimer_session(mots_de_passe.empreinte_jeton(jeton))

    def deconnecter_partout(self, pseudonyme: str) -> None:
        self.depot.supprimer_sessions(pseudonyme)

    def sessions(self, pseudonyme: str, jeton: str) -> list[SessionVisible]:
        """Sessions ouvertes du compte, la session de la requête d'abord, puis la plus récemment active.

        Les sessions expirées sont effacées au passage (elles ne sont plus utilisables).
        """
        maintenant, actuelle = self.horloge(), mots_de_passe.empreinte_jeton(jeton)
        visibles = []
        for empreinte, s in self.depot.sessions(pseudonyme):
            if s.expire_le <= maintenant:
                self.depot.supprimer_session(empreinte)
                continue
            visibles.append(SessionVisible(identifiant_public(empreinte), s.appareil, s.cree_le, s.vue_le, s.expire_le,
                                           empreinte == actuelle))
        return sorted(visibles, key=lambda v: (not v.actuelle, -(v.vue_le or v.cree_le).timestamp()))

    def fermer_session(self, pseudonyme: str, identifiant: str) -> bool:
        """Ferme la session du compte qui porte cet identifiant public ; faux si aucune ne le porte."""
        for empreinte, _ in self.depot.sessions(pseudonyme):
            if identifiant_public(empreinte) == identifiant:
                self.depot.supprimer_session(empreinte)
                return True
        return False

    def deconnecter_autres(self, pseudonyme: str, jeton: str) -> None:
        """Ferme toutes les sessions du compte sauf celle de ce jeton."""
        self.depot.supprimer_sessions(pseudonyme, sauf=mots_de_passe.empreinte_jeton(jeton))

    def changer_mot_de_passe(self, pseudonyme: str, jeton: str, ancien: str, nouveau: str) -> None:
        """Change le mot de passe ; les AUTRES sessions du compte sont fermées, celle-ci reste ouverte."""
        compte = self.depot.compte(pseudonyme)
        if compte is None or not mots_de_passe.verifier(ancien, compte.hache):
            raise IdentifiantsInvalides("mot de passe actuel incorrect")
        self._controler_mot_de_passe(nouveau)
        self.depot.changer_hache(pseudonyme, mots_de_passe.hacher(nouveau, self.config["scrypt"]))
        self.depot.supprimer_sessions(pseudonyme, sauf=mots_de_passe.empreinte_jeton(jeton))

    def profil(self, pseudonyme: str) -> Profil:
        compte = self.depot.compte(pseudonyme)
        if compte is None:
            raise IdentifiantsInvalides("compte inconnu")
        return Profil(compte.pseudonyme, compte.cree_le, self.depot.compter_sessions(pseudonyme, self.horloge()))

    # ---------- limitation des tentatives
    def _controler_blocage(self, cle: str) -> None:
        with self._verrou:
            echecs, dernier = self._echecs.get(cle, (0, None))
        if echecs >= self.config["essais_max"] and dernier is not None:
            reste = self.config["blocage_s"] - (self.horloge() - dernier).total_seconds()
            if reste > 0:
                raise TropDeTentatives(int(reste) + 1)
            with self._verrou:
                self._echecs.pop(cle, None)

    def _noter_echec(self, cle: str) -> None:
        with self._verrou:
            echecs, _ = self._echecs.get(cle, (0, None))
            self._echecs[cle] = (echecs + 1, self.horloge())
