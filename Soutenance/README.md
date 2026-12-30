# Soutenance : PFA 08, tuteur pédagogique intelligent

Livrables de fin de projet. BAID Yahya et BOUKA Wenn, EMSI, année 2026–2027. Encadrant : Pr. Mohammed MESTARI.

| Fichier | Contenu |
|---|---|
| `Rapport_PFA08_latex.pdf` | Rapport final en LaTeX, sur le plan proposé par l'encadrant, avec diagrammes UML (49 pages) |
| `rapport_latex/` | Source LaTeX du rapport (`rapport.tex`), avec ses figures et captures ; se compile avec `tectonic rapport.tex` ou `pdflatex` (deux passes) |
| `Presentation_PFA08.pdf` / `.pptx` | Présentation de soutenance en 19 diapositives, construite autour du parcours de l'apprenant, avec la vidéo intégrée et des notes pour l'orateur |
| `Demo_PFA08.mp4` | Démonstration vidéo du démonstrateur web, muette et légendée |
| `Script_demo.md` | Déroulé de la vidéo et texte à dire pendant la projection |
| `captures/` | Captures d'écran utilisées dans le rapport et la présentation : `c*` pour le web, `m*` pour l'application mobile |
| `figures/` | Logo de l'EMSI (site officiel emsi.ma), logo du tuteur, schéma d'architecture, graphe des prérequis, diagrammes de cas d'utilisation et d'activité (extraits du rapport) |
| `outils/` | Scripts qui produisent ces fichiers (voir plus bas) |

Le PDF s'ouvre dans un navigateur. La vidéo est un MP4 (H.264, 1280 × 800) : elle se lit partout, et s'insère dans PowerPoint.

## Comment ces fichiers ont été produits

Les captures et la vidéo ont été enregistrées sur le démonstrateur lancé en local, avec l'API en mémoire (aucune base réelle). Les comptes de démonstration n'existent que le temps de l'enregistrement. Chrome est piloté sans fenêtre par le protocole DevTools.

| Script | Rôle |
|---|---|
| `outils/captures.mjs` | Captures d'écran du web |
| `outils/captures_mobile.mjs` | Captures de l'application mobile, rendue dans Chrome au format d'un téléphone (390 × 844) |
| `outils/video.mjs`, `outils/assembler_mp4.py` | Vidéo : enregistrement des images, puis assemblage en MP4 par ffmpeg (`assembler_video.py` : même chose en WebM) |
| `outils/presentation.js` | Présentation, avec `pptxgenjs` |
| `outils/ppt_vers_pdf.ps1` | Conversion de la présentation en PDF par PowerPoint |

Pour reconstruire, exécutez `npm install` dans `outils/`, puis `node presentation.js`. Le rapport se compile depuis `rapport_latex/`.

Les chiffres cités viennent des rapports du dépôt (`reports/`) et du journal des décisions (`docs/journal_decisions.md`).
