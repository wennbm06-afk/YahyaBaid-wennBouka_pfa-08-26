---
doc_id: proc_v03_voyant_moteur_obd
title: "Procédure atelier - Témoin d'anomalie du moteur (MIL) et lecture des codes OBD (Jeep)"
family: voiture
model: "Jeep Compass, Renegade, Wrangler"
doc_type: procedure
access_groups: [atelier_auto, chef_atelier]
---

# PROC-V-03 - Témoin d'anomalie du moteur et lecture des codes OBD

Version 2.0 - Atelier MaintiDoc (fictif).

## 1. Reconnaître le témoin

Le manuel Compass 2026 le nomme « témoin d'avertissement d'entretien requis ou d'anomalie du
moteur » (p. 112). Il représente un bloc moteur, de couleur **jaune / orange**. Il s'allume
brièvement à la mise du contact (autotest), puis doit s'éteindre.

| État du témoin | Interprétation habituelle | Conduite à tenir |
|---|---|---|
| Fixe | Défaut détecté, souvent lié aux émissions | Rendez-vous atelier rapide, lecture des codes |
| Clignotant | Ratés de combustion importants, risque d'endommager le catalyseur | Réduire la charge et faire contrôler sans attendre ; suivre la consigne exacte du manuel du modèle |
| Allumé avec perte de puissance | Mode dégradé possible | Diagnostic avant de reprendre la route |

## 2. Lecture des codes

1. Repérer la prise de diagnostic OBD II (16 broches), sous la planche de bord côté conducteur. Le manuel Compass 2026 traite du système de diagnostic embarqué et de sa cybersécurité p. 117.
2. Brancher l'outil, contact mis, moteur arrêté.
3. Relever **tous** les codes (mémorisés et en attente) et les données figées (« freeze frame ») : régime, température, charge, vitesse au moment du défaut.
4. Sur les Jeep récentes, une passerelle de sécurité peut limiter certaines fonctions d'un outil non authentifié (effacement des codes, réglages). La lecture des codes génériques reste en principe possible : en cas de blocage, utiliser un outil autorisé par le constructeur.
5. Ne jamais effacer les codes avant de les avoir enregistrés dans l'historique.
6. Consulter les fiches OBD-01 à OBD-05 et le manuel. Un code indique un symptôme détecté par le calculateur, pas forcément la pièce à remplacer.
7. Confirmer par des mesures (multimètre, test d'étanchéité, essai d'allumage...).
8. Après réparation, effacer les codes, faire un essai routier et vérifier que le témoin ne se rallume pas.

## 3. Exemples fréquents

| Code | Famille | Première vérification |
|---|---|---|
| P0300 à P0304 | Ratés d'allumage | Bougies, bobines, injecteurs du cylindre concerné |
| P0171 | Mélange pauvre | Prise d'air, débitmètre, pression carburant |
| P0420 | Efficacité catalyseur | Sondes lambda, échappement, catalyseur |
| P0128 | Température moteur trop basse | Thermostat, sonde de température |

## 4. À reporter dans l'ordre de réparation

Codes relevés, données figées, état du témoin (fixe ou clignotant), kilométrage, photos du tableau
de bord, mesures effectuées.
