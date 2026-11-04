---
doc_id: guide_c02_voyants_voiture_vs_moto
title: "Guide - Voyants semblables, significations différentes : Jeep contre scooter/moto Honda"
family: commun
doc_type: guide
access_groups: [atelier_auto, atelier_moto, chef_atelier]
---

# GUIDE-C-02 - Voyants semblables entre Jeep et deux-roues Honda

Version 2.0 - Atelier MaintiDoc (fictif). Ce guide recense les cas où un pictogramme identique ou
très proche n'appelle pas la même conduite selon le véhicule. Colonne Jeep : manuel Compass 2026
(édition Canada). Colonne Honda : manuels PCX125 2023 et SH300 (2011).

| Pictogramme | Jeep (Compass, Renegade, Wrangler) | Scooter / moto Honda | Piège fréquent |
|---|---|---|---|
| Moteur orange | Témoin d'anomalie du moteur (p. 112), lecture par prise OBD II (PROC-V-03) | Témoin PGM-FI ; lecture par outil constructeur ou clignotements selon modèle (PROC-M-04) | Appliquer la procédure ou l'outil voiture à un scooter |
| ABS | Jaune (p. 111) ; s'éteint après l'autotest à la mise du contact | Orange ; reste allumé jusqu'à environ 10 km/h sur PCX125 et SH300 : autotest normal | Diagnostiquer un défaut ABS sur un scooter à l'arrêt |
| Burette d'huile rouge | Pression d'huile insuffisante : arrêt immédiat (p. 110, PROC-V-06) | Absente du manuel PCX125 : niveau contrôlé à la jauge | Chercher ce témoin sur un scooter qui n'en a pas |
| Thermomètre | Rouge : surchauffe (p. 109) ; jaune distinct : bas niveau de liquide (p. 112) | SH300 : jauge de température, zone rouge = arrêter le moteur ; PCX125 : témoin de température élevée (p. 40) ; MSX125 refroidie par air | Confondre jauge et témoin, ou chercher une sonde sur un moteur à air |
| Batterie rouge | Défaut du circuit de charge (p. 109, PROC-V-04) | Pas de témoin de charge décrit : contrôle de tension à l'atelier | - |
| N vert | Sans objet | Point mort engagé (MSX125 uniquement) | Le prendre pour une anomalie |
| Béquille | Sans objet | Béquille latérale sortie : démarrage bloqué, moteur coupé (PCX125 p. 73) | Diagnostiquer une panne de démarreur |
| Démarrage bloqué | Sans objet (pédale de frein pour démarrer selon version) | Scooters : démarreur actif seulement levier de frein arrière serré (PCX125 p. 74, SH300) | Diagnostiquer une panne de démarreur |
| Clé ou outil | Indicateur d'entretien / vidange | Indicateur de vidange : 1 000 km puis environ tous les 6 000 km (PCX125 p. 29) | Le confondre avec un défaut moteur |
| 4x4 / 4WD Low | Indicateur de gamme basse ou de blocage (p. 114) ; avertissement jaune 4x4 = défaut (p. 113) | Sans objet | Traiter un témoin d'information comme une panne |
| Stop/Start, Idling Stop | Vert : actif (p. 115) ; jaune : entretien du système (p. 113) | Témoin Idling Stop (PCX125, SH150i) : moteur arrêté par le système, fonctionnement normal | Croire que le moteur a calé |

## Règle pour l'assistant

Avant d'interpréter un voyant, l'assistant identifie la **famille** (voiture ou deux-roues) et le
**modèle**. Si la photo ne permet pas de les identifier, il demande une précision au lieu de
répondre avec un manuel qui ne correspond pas au véhicule. Pour une Jeep, il signale aussi que le
manuel disponible est une édition nord-américaine si la question porte sur un équipement propre au
marché.
