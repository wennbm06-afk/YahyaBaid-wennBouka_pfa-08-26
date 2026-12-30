# Soutenance : PFA 08, tuteur pédagogique intelligent

Livrables de fin de projet. BAID Yahya et BOUKA Wenn, EMSI, année 2026–2027. Encadrant : Pr. Mohammed MESTARI.

| Fichier | Contenu |
|---|---|
| `Rapport_final_PFA08.pdf` / `.docx` | Rapport final : contexte, notions, données, suivi des connaissances, recommandation, architecture, assistant, interfaces, tests, bilan |
| `Presentation_PFA08.pdf` / `.pptx` | Présentation de soutenance en 14 diapositives, avec des notes pour l'orateur |
| `Demo_PFA08.webm` | Démonstration vidéo du démonstrateur web, muette et légendée |
| `Script_demo.md` | Déroulé de la vidéo et texte à dire pendant la projection |
| `captures/` | Captures d'écran utilisées dans le rapport et la présentation |
| `figures/` | Logo de l'EMSI (site officiel emsi.ma) et schéma d'architecture |
| `outils/` | Scripts qui produisent ces fichiers (voir plus bas) |

Le PDF et le WebM s'ouvrent dans un navigateur (Chrome, Edge, Firefox). Le WebM se lit aussi dans VLC et dans le Lecteur multimédia de Windows.

## Comment ces fichiers ont été produits

Les captures et la vidéo ont été enregistrées sur le démonstrateur lancé en local, avec l'API en mémoire (aucune base réelle). Les comptes de démonstration n'existent que le temps de l'enregistrement. Chrome est piloté sans fenêtre par le protocole DevTools.

| Script | Rôle |
|---|---|
| `outils/captures.mjs` | Captures d'écran |
| `outils/video.mjs` et `outils/assembler_video.py` | Vidéo : enregistrement des images, puis assemblage en WebM par ffmpeg |
| `outils/rapport.js` et `outils/contenu_rapport.js` | Rapport, avec la bibliothèque `docx` |
| `outils/presentation.js` | Présentation, avec `pptxgenjs` |
| `outils/word_vers_pdf.ps1` et `outils/ppt_vers_pdf.ps1` | Conversion en PDF par Word et PowerPoint |

Pour reconstruire, exécutez `npm install` dans `outils/`, puis `node rapport.js` et `node presentation.js`.

Les chiffres cités viennent des rapports du dépôt (`reports/`) et du journal des décisions (`docs/journal_decisions.md`).
