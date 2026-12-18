# Protocole R11 — recueil de traces Python réelles (PROJET, non scellé)

> **Statut : projet préparé en S8, étape C3 (18/12/2026). AUCUN recueil n'a eu lieu et aucun ne peut avoir lieu**
> avant : (1) la validation formelle de ce protocole par l'encadrant (expertise S6, Q5 : « accord de principe
> conditionné ; aucun recueil avant validation formelle ») ; (2) l'accord de l'école ; (3) le remplissage de
> toutes les valeurs marquées **[à fixer]**, qui ne sont pas des choix du binôme seul ou de l'assistant.
> Une fois validé, le protocole sera scellé (commit dédié, sans code d'analyse), comme les protocoles S5 à S7.

## 1. Pourquoi ce recueil

Les campagnes S5 à S7 comparent des règles face à un apprenant **simulé** : « un test passé par un script n'est pas
un élève ». Les a priori BKT du démonstrateur (K_ref) sont des valeurs fixées à la main, sans données Python
(décision de S1 : aucun paramètre ASSISTments transféré). Ce recueil doit permettre, plus tard et sous un protocole
d'analyse scellé à part :

- d'estimer les paramètres BKT sur des réponses réelles à la banque du démonstrateur ;
- de confronter la décision du tuteur (« maîtrisée ») à une mesure **indépendante** du tuteur (post-test) ;
- de décrire, sans prétention causale, l'évolution entre prétest, post-test et transfert.

Ce recueil ne vise **pas** à démontrer une efficacité pédagogique : sans groupe témoin tiré au sort et sans effectif
calculé, aucune conclusion de ce type ne sera tirée.

## 2. Participants

| Point | Proposition | À décider |
|---|---|---|
| Public | étudiants volontaires de l'EMSI, débutants en Python | filière et niveau **[à fixer]** |
| Âge | **majeurs uniquement** (pas de recueil auprès de mineurs) | — |
| Effectif | **[à fixer]**, justifié avant le scellement (précision visée sur les paramètres BKT) | encadrant |
| Inclusion | volontariat, consentement écrit signé, accès à un poste | — |
| Exclusion | refus ou retrait du consentement ; personne évaluée par le binôme ou l'encadrant dans un cours en cours | encadrant |
| Contrepartie | aucune note, aucun bonus, aucun effet sur l'évaluation des cours | école |

Le volontariat doit être réel : la sollicitation ne passe pas par une personne qui note les participants dans un
cours en cours **[modalité de sollicitation à fixer]**.

## 3. Déroulement

| Phase | Contenu | Durée |
|---|---|---|
| 0. Information et consentement | notice (§5), questions, signature ; attribution d'un pseudonyme (§6) | **[à fixer]** |
| 1. Prétest | épreuve papier ou sur poste, **hors du tuteur**, items distincts de la banque d'exercices | **[à fixer]** |
| 2. Sessions avec le tuteur | démonstrateur en configuration K_ref (seuil seul), mode libre et mode objectif ; traces enregistrées | nombre et durée **[à fixer]** |
| 3. Post-test indépendant | forme parallèle du prétest (mêmes compétences, items différents, jamais vus dans le tuteur) | **[à fixer]** |
| 4. Transfert | problèmes nouveaux combinant plusieurs compétences du noyau, absents de la banque | **[à fixer]** |
| Délai prétest → post-test | **[à fixer]** | — |

Règles :
- **Indépendance des épreuves** : prétest, post-test et transfert sont rédigés et validés **avant** le recueil, par
  une personne qui ne voit pas les traces du tuteur **[rédacteur et relecteur à fixer]** ; leurs items ne sont pas
  dans la banque du démonstrateur et n'y entrent pas ensuite.
- **Correction** : grille écrite avant le recueil ; correction sans connaître les décisions du tuteur ni le
  pseudonyme associé (copies renumérotées) **[correcteur à fixer]**.
- **Compétences mesurées** : les 15 compétences du noyau, au moins **[à fixer]** items par compétence pour le
  post-test.
- La banque du démonstrateur est encore « à valider » (relecture R8 en attente, étape A2) : le recueil n'a lieu
  qu'après la relecture des exercices par l'encadrant.

## 4. Données recueillies (minimisation)

| Donnée | Recueillie | Raison |
|---|---|---|
| Pseudonyme attribué | oui | relier traces et épreuves sans identité |
| Code soumis, verdict, horodatage, exercice, état BKT versionné | oui | objet du recueil (tables `interaction`, `etat_maitrise`, `incident_correction`) |
| Copies de prétest, post-test, transfert | oui, sous pseudonyme | mesure indépendante |
| Nom, courriel, numéro d'étudiant | **non** dans les données d'étude ; seulement sur le formulaire de consentement, conservé à part | — |
| Adresse IP, navigateur, journaux du serveur web | **non** conservés au-delà du fonctionnement **[configuration à vérifier]** | inutile à l'étude |
| Âge, genre, autres caractéristiques | **non**, sauf décision motivée de l'encadrant | minimisation |

Le code soumis peut contenir, par inadvertance, des informations personnelles (nom dans un commentaire) : la
notice demande de ne pas en écrire ; avant toute analyse, les soumissions sont parcourues et ces informations
remplacées **[procédure et responsable à fixer]**.

## 5. Information et consentement

La notice remise avant signature indique, en termes simples :
- l'objet de l'étude, sa durée, ce qui est enregistré (§4) et ce qui ne l'est pas ;
- que la participation est volontaire, sans effet sur les notes, et que l'on peut **se retirer à tout moment sans
  justification** ;
- que les données d'un participant qui se retire sont supprimées sur demande, tant qu'elles n'ont pas été
  anonymisées de façon irréversible **[date ou événement de gel à fixer]** ;
- qui est responsable des données, qui y a accès, où elles sont gardées et combien de temps (§7) ;
- comment exercer ses droits (accès, rectification, suppression, opposition) et qui contacter **[contact à fixer]**.

Cadre légal : le recueil porte sur des données personnelles d'étudiants au Maroc. La conformité à la loi n° 09-08
relative à la protection des personnes physiques à l'égard du traitement des données à caractère personnel, et les
éventuelles formalités auprès de la CNDP, sont **à vérifier avec l'école** avant tout recueil ; ce document ne
remplace pas cet avis.

## 6. Pseudonymisation

- Chaque participant reçoit un **pseudonyme attribué** (tiré au hasard, sans lien avec son identité), et non un
  pseudonyme choisi : l'écran d'accueil actuel laisse l'apprenant choisir le sien, ce qui permettrait d'y écrire
  son nom. Pendant le recueil, seul le pseudonyme attribué est utilisé **[mise en œuvre à décider : consigne seule
  ou contrôle technique ; une modification de l'interface relève de la phase D et attend la clôture de E1 à E4]**.
- La **table de correspondance** pseudonyme ↔ identité n'existe que sur papier ou dans un fichier chiffré, gardé
  par une seule personne **[à fixer]**, hors du dépôt et hors de la base du tuteur ; elle ne sert qu'au retrait.
- La base du tuteur ne contient que l'identifiant dérivé du pseudonyme (`uuid_apprenant`, UUID v5 dans un espace
  fixe) : elle ne contient aucune identité.
  Cette dérivation est déterministe : quiconque connaît un pseudonyme retrouve l'identifiant. C'est une raison
  de plus pour attribuer des pseudonymes aléatoires et ne jamais les publier.

## 7. Conservation, accès et suppression

| Point | Règle |
|---|---|
| Lieu | serveur ou poste de l'école **[à fixer]** ; jamais un dépôt Git, un service en ligne non approuvé ni une clé USB non chiffrée |
| Chiffrement | disque ou archive chiffrés **[moyen à fixer]** |
| Accès | le binôme et l'encadrant, nominativement **[liste à fixer]** |
| Durée | **[à fixer]** (fin du PFA, ou durée fixée par l'école) |
| Table de correspondance | détruite dès la fin de la période de retrait **[date à fixer]** |
| Suppression | à l'échéance : base, copies et sauvegardes effacées ; procès-verbal daté et signé par **[à fixer]** |
| Dépôt Git | n'accueille **aucune** donnée de participant, brute ou dérivée individuelle ; seuls des agrégats non réidentifiants pourront y entrer, après accord de l'encadrant |

## 8. Ce qui sera analysé (annonce ; protocole d'analyse scellé à part, avant tout accès aux données)

- Estimation des paramètres BKT par compétence sur les traces réelles ; comparaison aux a priori K_ref et K_b.
- Accord entre la décision du tuteur en fin de sessions et la réussite au post-test, par compétence
  (précision, rappel), pour D_BKT et, à titre descriptif, D_E.
- Évolution prétest → post-test → transfert, descriptive, sans conclusion causale.

Ce protocole d'analyse fixera à l'avance les mesures, les seuils, les intervalles et le traitement des données
manquantes, comme en S5 à S7.

## 9. Conditions à réunir avant tout recueil (liste de contrôle)

- [ ] Ce protocole validé formellement par l'encadrant, valeurs **[à fixer]** remplies, puis scellé.
- [ ] Accord de l'école ; avis sur la loi 09-08 et les formalités CNDP.
- [ ] Banque d'exercices relue par l'encadrant (R8, étape A2) ; épreuves pré/post/transfert rédigées et relues.
- [ ] Notice d'information et formulaire de consentement relus par l'encadrant.
- [ ] Pseudonymes attribués préparés ; table de correspondance et lieu de conservation prêts.
- [ ] Bac à sable : exécuter du code d'étudiants réels sur un poste demande l'isolement renforcé prévu en E8
  (conteneur sans réseau, utilisateur non privilégié, quotas) ; décision de l'encadrant sur ce prérequis.
- [ ] Protocole d'analyse (§8) scellé.

## 10. Questions pour l'encadrant et l'école

1. Effectif, public et calendrier du recueil.
2. Qui rédige et relit les épreuves indépendantes ; qui corrige.
3. Démarches auprès de l'école et, si nécessaire, de la CNDP ; qui est responsable du traitement.
4. Lieu, durée de conservation, liste des accès.
5. Faut-il le bac à sable renforcé (E8) avant le recueil ?
6. Pseudonyme attribué : consigne seule, ou contrôle technique dans l'interface (phase D) ?
