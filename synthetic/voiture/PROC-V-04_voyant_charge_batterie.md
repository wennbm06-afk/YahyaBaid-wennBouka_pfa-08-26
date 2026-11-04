---
doc_id: proc_v04_voyant_charge_batterie
title: "Procédure atelier - Témoin rouge de charge de la batterie et contrôle du circuit de charge (Jeep)"
family: voiture
model: "Jeep Compass, Renegade, Wrangler (12 V)"
doc_type: procedure
access_groups: [atelier_auto, chef_atelier]
---

# PROC-V-04 - Témoin de charge de la batterie

Version 2.0 - Atelier MaintiDoc (fictif).

## 1. Signification

Le manuel Compass 2026 classe le « témoin d'avertissement de charge de la batterie » parmi les
témoins **rouges** (p. 109). Allumé moteur tournant, il signale en général que le circuit de charge
ne recharge plus la batterie 12 V. Le véhicule fonctionne alors sur la réserve de la batterie et
peut s'arrêter.

Ne pas le confondre avec :
- le témoin jaune d'anomalie du moteur (PROC-V-03) ;
- le témoin jaune d'entretien du système d'arrêt et de démarrage (manuel Compass 2026, p. 113), qui signale un défaut de la fonction Stop/Start ;
- sur un scooter Honda, l'absence de témoin de charge sur la plupart des modèles (voir GUIDE-C-02).

## 2. Contrôles

| Mesure | Valeur indicative | Interprétation |
|---|---|---|
| Tension batterie au repos, moteur arrêté | Environ 12,6 V | Batterie chargée |
| Tension batterie, moteur arrêté | Sous 12,2 V | Batterie déchargée, recharger puis tester |
| Tension moteur tournant au ralenti | Environ 13,8 à 14,5 V | Charge correcte (peut varier : alternateur piloté sur véhicule Stop/Start) |
| Tension moteur tournant | Proche de la tension à l'arrêt | Pas de charge : alternateur, courroie, connexions |

Ordres de grandeur d'atelier : se référer aux données du constructeur et du fabricant de batterie.
Les versions hybrides (e-Hybrid, 4xe) ont un circuit haute tension : **hors périmètre** sans
habilitation électrique (POL-C-01).

## 3. Étapes

1. Contrôler la courroie d'accessoires (présence, tension, état).
2. Courroie cassée : **ne pas faire rouler le véhicule**. Selon le moteur, elle peut aussi entraîner la pompe à eau, d'où un risque de surchauffe.
3. Mesurer les tensions du tableau.
4. Contrôler les cosses et la masse moteur (oxydation, serrage).
5. Tester la batterie avec un testeur adapté à sa technologie (AGM ou EFB fréquente sur véhicule Stop/Start).
6. Noter les résultats et préparer l'ordre de réparation.
