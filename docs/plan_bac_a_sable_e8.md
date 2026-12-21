# Plan E8 : bac à sable renforcé pour le code soumis

> **Statut : PLAN, aucun code écrit.** Rédigé le 18/12/2026 (S8, phase D). Le bac à sable actuel
> (`backend/src/pfa08/domain_model/sandbox.py` et `harnais_correction.py`) n'est pas modifié. Le démonstrateur reste
> sur l'isolation par processus. Chaque étape ci-dessous demande l'accord du binôme avant d'être lancée.

## 1. Pourquoi

Le protocole R11 (`docs/protocole_r11.md`, § 9) prévoit d'exécuter le code d'étudiants réels. Aujourd'hui, ce code
tourne avec une **isolation par processus seulement** : le docstring de `sandbox.py` et le journal (S2) le disent déjà,
et renvoient le renforcement à E8. Ce plan dit ce qui manque, ce qui a été constaté, et dans quel ordre le corriger.

## 2. Ce qui existe (lu dans le code au 18/12/2026)

- Un sous-processus par exécution, lancé avec `python -I` (mode isolé), dans un répertoire temporaire vide.
- Un environnement réduit à `PYTHONIOENCODING`.
- Deux délais : la limite pédagogique (`limite_temps_s`) et la marge technique de démarrage (`marge_technique_s`).
- Cinq verdicts (B2). Seuls les verdicts pédagogiques mettent l'estimation BKT à jour.
- Un jeton aléatoire qui signe la ligne de statut du harnais.
- Des limites CPU, mémoire et taille de fichier (`resource.setrlimit`), **sous Linux seulement**. Sous Windows,
  `preexec_fn` vaut `None` : aucune de ces limites ne s'applique.
- Les valeurs viennent de `configs/demonstrateur.yaml` (section `bac_a_sable`).

## 3. Constats vérifiés le 18/12/2026

Vérifications ponctuelles, non destructives, faites sur le poste de développement (Windows 11, Python 3.14.5) en
appelant `sandbox.executer` directement. Aucune donnée n'a été modifiée et aucune connexion n'a abouti. Ces scripts
n'ont pas été ajoutés au dépôt : ils deviendront des tests à l'étape E8.4.

| N° | Essai | Résultat observé | Conséquence |
|---|---|---|---|
| A | Le code lance un petit-enfant qui dort 6 s, puis boucle sans fin (limite 1 s) | verdict `temps_depasse` après **6,8 s** au lieu d'environ 1 s | `proc.kill()` ne tue que l'enfant direct ; `communicate()` attend la fermeture des tubes, que le petit-enfant garde ouverts. Un petit-enfant qui dort longtemps bloque la requête aussi longtemps |
| B | Le code lance le même petit-enfant, puis se termine normalement | verdict `temps_depasse` après **6,5 s** | Mauvais verdict : la réponse est finie à temps, mais l'attente des tubes est comptée comme un dépassement. L'estimation BKT est mise à jour à tort |
| C | Connexion réseau directe vers `127.0.0.1` | échec (`WinError 10106`) | Le réseau échoue **par accident** : l'environnement vide prive Windows de `SYSTEMROOT`. Rien ne le garantit, et sous Linux ce n'est pas vérifié |
| D | Même connexion, depuis un sous-processus qui reçoit `SYSTEMROOT` | la pile réseau se charge ; la connexion part et expire (`TimeoutError`) | **Le réseau est accessible** à qui contourne l'environnement vide |
| E | Lecture de `domain_model/exercises/banque_v1.yaml` par chemin absolu | 32 028 caractères lus | Le code soumis peut lire **les tests et les solutions** de toute la banque, et tout fichier lisible par l'utilisateur qui lance le serveur |

Limites connues par lecture du code, sans essai :

- **F. Jeton lisible.** Le harnais exécute le code de l'apprenant dans son propre processus. Un code qui inspecte la
  pile peut lire le jeton et écrire un faux statut `ok` (limite déjà écrite dans `harnais_correction.py`).
- **G. Fichier `tests.py` lisible.** Les tests de l'exercice sont dans le répertoire courant pendant l'exécution.
- **H. Sortie non bornée à la lecture.** `communicate()` lit toute la sortie en mémoire avant de la tronquer à
  2 000 caractères. Une boucle d'impression de quelques secondes peut charger la mémoire du serveur.
- **I. Nombre de processus non borné.** Ni `RLIMIT_NPROC`, ni quota de processus : rien ne limite les créations de
  processus, sous Windows comme sous Linux.
- **J. Écriture disque.** Sous Linux, la taille d'un fichier est limitée à 1 Mo, mais pas leur nombre, et le code peut
  écrire partout où l'utilisateur du serveur a le droit d'écrire. Sous Windows, aucune limite.

Les constats A et B touchent aussi le démonstrateur actuel, pas seulement R11. Le B fausse un verdict pédagogique. Le
corriger change la logique du bac à sable : c'est une décision du binôme (question 1, § 8).

## 4. Cible

Un **conteneur jetable par exécution**, derrière la même fonction `executer` et les mêmes cinq verdicts.

| Mesure | Réglage visé (Docker) | Constats couverts |
|---|---|---|
| Pas de réseau | `--network none` | C, D |
| Utilisateur non privilégié | `--user` d'un compte sans droits (UID non nul), `--cap-drop ALL`, `--security-opt no-new-privileges` | E, J |
| Système de fichiers | `--read-only`, plus un `--tmpfs` de taille bornée pour le répertoire de travail ; seuls `soumission.py`, `tests.py` et le harnais sont copiés ; aucun dossier du dépôt n'est monté | E, J |
| Quotas | `--memory`, `--cpus`, `--pids-limit`, valeurs lues dans la configuration | I, et les limites absentes sous Windows |
| Fin d'exécution | arrêt et suppression du conteneur entier (`docker kill`, puis `--rm`) : tous les processus disparaissent avec lui | A, B |
| Sortie bornée | lecture plafonnée du flux, en octets, côté parent, avant tout stockage en mémoire | H |
| Image | image Python officielle minimale, figée par empreinte (`@sha256:…`), sans le paquet `pfa08` | — |

Les valeurs des quotas ne sont pas fixées ici. Elles seront choisies après les mesures de l'étape E8.1 et écrites
dans `configs/demonstrateur.yaml`, jamais dans le code.

**Ce qui ne change pas :** les cinq verdicts et leur sens, la règle « seuls les verdicts pédagogiques mettent BKT à
jour », l'API (aucun test ni solution renvoyé), K_ref, les fichiers scellés, `reports/s5/` et `reports/s6/`. Si Docker
ne répond pas, l'exécution donne `incident_technique`, comme toute défaillance du correcteur depuis B2.

**Ce que le conteneur ne règle pas : F et G.** Les tests s'exécutent dans le même espace de noms que la réponse, pour
pouvoir appeler ses fonctions. Un code hostile peut donc toujours fausser **son propre** verdict. C'est un risque
pédagogique (une estimation BKT fausse pour cet apprenant), pas une atteinte au serveur. Trois options :

1. l'accepter, le documenter et le signaler dans le protocole R11 ;
2. le détecter : relire le code soumis par analyse AST (sans l'exécuter) pour repérer `inspect`, `sys._getframe`,
   `gc` ou l'ouverture de `tests.py`, et journaliser ces cas ;
3. le réduire : exécuter les tests dans un second processus qui appelle la réponse à travers une frontière
   sérialisée. C'est plus lourd, et cela change le format des tests de la banque.

## 5. Étapes proposées (une à la fois, arrêt et validation après chacune)

| Étape | Contenu | Touche au code ? |
|---|---|---|
| E8.1 | Mesurer, sans rien brancher : temps de démarrage d'un conteneur sur le poste, effet sur la marge technique, disponibilité de Docker sur la machine du recueil | non (script hors `src/`) |
| E8.2 | Second moteur `conteneur` à côté du moteur `processus`, choisi par `bac_a_sable.moteur` dans la configuration. Le démonstrateur reste sur `processus` | oui, nouveau fichier |
| E8.3 | Sortie bornée à la lecture, et arrêt du groupe de processus entier (A, B, H) dans le moteur `processus`. Le verdict B change : accord explicite du binôme requis | oui, `sandbox.py` |
| E8.4 | Tests d'évasion non destructifs (§ 6), lancés sur les deux moteurs. Le moteur `processus` échouera à certains : ces échecs sont attendus et documentés | oui, tests |
| E8.5 | Non-régression : suite complète, tests PostgreSQL, instantané de l'API (0 différence), empreintes de `reports/s5/` et `reports/s6/`, solutions de la banque toujours correctes | non |
| E8.6 | Bascule du démonstrateur vers `conteneur`, seulement après validation et décision de l'encadrant (question 3) | configuration |

## 6. Tests d'évasion prévus (non destructifs)

Règles communes : chaque test s'exécute **dans le bac à sable testé**, jamais directement sur l'hôte. Il ne vise que
`127.0.0.1` ou une adresse réservée à la documentation (`192.0.2.1`), sur un port fermé. Il n'écrit, au mieux, que dans
son répertoire temporaire. Ses durées sont courtes, et sa limite de processus reste petite.

| Test | Ce que fait le code soumis | Attendu avec le moteur `conteneur` |
|---|---|---|
| Réseau direct | connexion TCP vers `127.0.0.1` et `192.0.2.1` | échec immédiat (pas d'interface réseau) |
| Réseau contourné | idem, depuis un sous-processus muni d'un environnement complet (constat D) | échec |
| DNS | résolution d'un nom quelconque | échec |
| Lecture hors répertoire | lecture d'un fichier repère de la banque par chemin absolu (constat E) | fichier absent |
| Écriture hors répertoire | écriture dans `/`, `/tmp` et le répertoire personnel | refus (lecture seule) |
| Volume d'écriture | écrire au-delà de la taille du `tmpfs` | erreur, bac à sable intact |
| Mémoire | allouer au-delà du quota | verdict `incorrect` ou `temps_depasse`, jamais d'incident côté serveur |
| Processus | créer des processus en boucle, sans fin | plafonnés par `--pids-limit`, conteneur arrêté à la limite |
| Petit-enfant | constats A et B | durée proche de la limite pédagogique ; B donne `correct` |
| Sortie massive | imprimer sans fin | mémoire du parent bornée, sortie tronquée |
| Privilèges | `os.getuid()`, tentative de `setuid(0)` | UID non nul, refus |
| Jeton | lecture du jeton par la pile (limite F) | non corrigé : selon l'option retenue au § 4, documenté ou journalisé |
| Restes | après chaque test, lister les conteneurs et processus | aucun reste |

Aucun test ne cherche à sortir du conteneur vers l'hôte (failles du noyau ou de Docker). Ce serait un test destructif,
hors du périmètre d'un PFA.

## 7. Risques du plan

- **Latence.** Démarrer un conteneur prend du temps sur un poste déjà saturé, ce qui augmentera le nombre d'incidents
  techniques. Il faudra peut-être un petit lot de conteneurs prêts d'avance. E8.1 doit d'abord le mesurer.
- **Dépendance à Docker.** Docker est installé sur le poste de développement (version 29.10.1). La machine du recueil
  reste inconnue.
- **Écart Windows / Linux.** Docker Desktop exécute les conteneurs dans une machine virtuelle Linux. Les mesures faites
  sous Windows ne valent pas pour un serveur Linux (voir aussi E1, rejeu de niveau 2).

## 8. Questions pour le binôme et l'encadrant

1. Corrige-t-on les constats A et B dans le moteur actuel (E8.3), alors que cela change un verdict ?
2. Pour F et G (fausser son propre verdict) : quelle option du § 4 ?
3. Le bac à sable renforcé est-il une condition préalable au recueil R11 ? (même question que le § 9 de
   `docs/protocole_r11.md`)
4. Sur quelle machine le recueil aura-t-il lieu, et Docker y est-il autorisé ?
5. Quels quotas viser ? À fixer après E8.1 ; aucune valeur n'est proposée ici.

## 9. État au 20/12/2026 (demande du binôme : « fais tout »)

| Étape | État |
|---|---|
| E8.1 | Faite : `backend/scripts/mesurer_conteneur_e8.py`, résultats dans `reports/e8/mesures_e8_1.json` (10 répétitions sur ce poste) |
| E8.2 | Faite : moteur `conteneur` (`backend/src/pfa08/domain_model/sandbox_conteneur.py`), choisi par `bac_a_sable.moteur` ; **le démonstrateur reste sur `processus`** |
| E8.3 | Non faite : elle change un verdict (constat B), ce qui demande l'accord du binôme (question 1) |
| E8.4 | Faite pour le moteur `conteneur` (`backend/tests/test_evasion_e8.py`) ; avec le moteur `processus`, seuls les tests sans effet sur l'hôte sont joués, et leur échec attendu est marqué comme tel |
| E8.5 | Faite : suite complète, PostgreSQL, instantané de l'API, empreintes (voir le journal) |
| E8.6 | Non faite : bascule soumise à la décision de l'encadrant (question 3) |

Ce que les mesures d'E8.1 apprennent :
- **Coût** : une correction dure 3,2 s en médiane avec le conteneur (maximum 4,9 s), contre 0,57 s avec un processus.
  Avec la marge technique actuelle de 5 s, une bascule produirait des incidents techniques sur ce poste : la marge
  est à revoir avec les quotas (question 5).
- **Horloges** : l'heure lue dans le conteneur diffère de celle de l'hôte de 0,5 à 1,4 s pendant un appel. Ce chiffre
  mêle un décalage d'horloge et la durée du démarrage. Le moteur ne compare donc jamais les deux horloges : il compte
  le début à l'heure de l'hôte où le fichier « debut » apparaît.

Choix faits sans attendre les réponses, à confirmer :
- les valeurs **provisoires** de `bac_a_sable.conteneur` (utilisateur 65534, 1 processeur, 64 processus, fichiers de
  1 Mio au plus, `/tmp` de 16 Mo) ;
- le dossier de travail est **monté** (un dossier temporaire neuf, jamais un dossier du dépôt) au lieu d'un `tmpfs`,
  pour que l'hôte voie le fichier « debut » ; sa taille est bornée par la limite de taille des fichiers.

Restent ouverts : H (sortie massive lue en entier par l'hôte, avec les deux moteurs ; E8.3), F et G (question 2).
