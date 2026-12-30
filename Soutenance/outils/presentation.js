// Présentation de soutenance du PFA 08 (pptxgenjs). Usage : node presentation.js -> ../Presentation_PFA08.pptx
// Fil conducteur : le parcours de l'apprenant dans l'application, puis ce qu'il y a derrière, puis les résultats.
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
// Écriture des couleurs du thème dans le fichier (module externe, facultatif : chemin dans PPTX_APPLY_THEME).
const applyTheme = process.env.PPTX_APPLY_THEME ? require(process.env.PPTX_APPLY_THEME).applyTheme : null;

const ICI = __dirname;
const CAP = (n) => path.join(ICI, "../captures", n);
const FIG = (n) => path.join(ICI, "../figures", n);
const VIDEO = path.join(ICI, "../Demo_PFA08.mp4");
const SORTIE = path.join(ICI, "../Presentation_PFA08.pptx");

const THEME = {
  name: "PFA08 EMSI",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "222222", lt1: "FFFFFF", dk2: "1E8C45", lt2: "F2F2F2",
    accent1: "1E8C45", accent2: "7A3FC4", accent3: "E5A43A", accent4: "C0392B", accent5: "4F9A78", accent6: "666666",
    hlink: "1E8C45", folHlink: "7A3FC4",
  },
};
const H = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13,33 × 7,5 pouces
pres.title = "PFA 08 – Tuteur pédagogique intelligent";
pres.author = "BAID Yahya, BOUKA Wenn";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// Taille d'une image PNG (largeur, hauteur en pixels)
const taille = (f) => { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
const LOGO = FIG("logo_emsi.png");
const [lw, lh] = taille(LOGO);

// Gabarits : page de titre et page de contenu (titre en haut, pied de page discret)
pres.defineSlideMaster({
  title: "TITRE", background: { color: H.lt1 },
  objects: [
    { placeholder: { options: { name: "titre", type: "title", x: 0.9, y: 2.35, w: 11.5, h: 1.5, fontSize: 34, bold: true, color: C.text2, align: "center", valign: "middle" }, text: "" } },
    { placeholder: { options: { name: "sous", type: "body", x: 0.9, y: 3.85, w: 11.5, h: 0.6, fontSize: 18, color: C.text1, align: "center", valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENU", background: { color: H.lt1 },
  margin: [0.5, 0.6, 0.7, 0.6],
  objects: [
    { placeholder: { options: { name: "titre", type: "title", x: 0.6, y: 0.3, w: 12.1, h: 0.8, fontSize: 28, bold: true, color: C.text2, valign: "middle", align: "left" }, text: "" } },
    { image: { path: LOGO, x: 0.6, y: 6.98, w: (0.3 * lw) / lh, h: 0.3 } },
    { text: { text: "PFA 08 · BAID Yahya et BOUKA Wenn", options: { x: 4.2, y: 6.98, w: 5, h: 0.3, fontSize: 10, color: H.accent6, align: "center" } } },
  ],
  slideNumber: { x: 12.2, y: 6.98, w: 0.6, h: 0.3, fontSize: 10, color: H.accent6 },
});

let n = 0;
const diapo = (titre, notes) => {
  n += 1;
  const s = pres.addSlide({ masterName: "CONTENU", sectionTitle: section });
  s.addText(titre, { placeholder: "titre" });
  if (notes) s.addNotes(notes);
  return s;
};
let section = "";
const nouvelleSection = (t) => { section = t; pres.addSection({ title: t }); };

const texte = (s, t, o) => s.addText(t, { isTextBox: true, color: H.dk1, fontSize: 18, valign: "top", margin: 0.05, ...o });
// Liste à puces ; un élément [texte, true] est une sous-puce
const puces = (s, l, o) => {
  const taillePolice = o.fontSize || 18;
  return s.addText(l.map((p, i) => {
    const [t, sous] = Array.isArray(p) ? p : [p, false];
    return { text: t, options: { bullet: true, indentLevel: sous ? 1 : 0, fontSize: sous ? taillePolice - 2 : taillePolice, color: sous ? H.accent6 : H.dk1, breakLine: i < l.length - 1 } };
  }), { isTextBox: true, valign: "top", paraSpaceAfter: 8, margin: 0.05, ...o });
};
// Image posée par sa largeur, ou par sa hauteur si elle dépasse hmax ; fine bordure grise
const image = (s, f, x, y, w, hmax, cadre = true) => {
  const [l, h] = taille(f);
  let W = w, Hh = (w * h) / l;
  if (hmax && Hh > hmax) { Hh = hmax; W = (hmax * l) / h; x += (w - W) / 2; }
  if (cadre) s.addShape(pres.shapes.RECTANGLE, { x: x - 0.02, y: y - 0.02, w: W + 0.04, h: Hh + 0.04, fill: { color: "FFFFFF" }, line: { color: "BFBFBF", width: 0.75 } });
  s.addImage({ path: f, x, y, w: W, h: Hh, altText: path.basename(f) });
  return { x, y, w: W, h: Hh };
};
const legende = (s, t, r) => texte(s, t, { x: r.x, y: r.y + r.h + 0.08, w: r.w, h: 0.4, fontSize: 13, italic: true, color: H.accent6, align: "center" });

// 1. Page de titre
nouvelleSection("Introduction");
{
  n += 1;
  const s = pres.addSlide({ masterName: "TITRE", sectionTitle: section });
  s.addImage({ path: LOGO, x: 0.6, y: 0.45, w: (0.95 * lw) / lh, h: 0.95 });
  const [tw, th] = taille(FIG("logo_tuteur.png"));
  s.addImage({ path: FIG("logo_tuteur.png"), x: 12.73 - (1.05 * tw) / th, y: 0.4, w: (1.05 * tw) / th, h: 1.05 });
  texte(s, "Projet de fin d'année · 5IADY, groupe 1", { x: 0.9, y: 1.75, w: 11.5, h: 0.45, fontSize: 16, color: H.accent6, align: "center" });
  s.addText("Tuteur pédagogique intelligent pour apprendre Python", { placeholder: "titre" });
  s.addText("Modélisation des connaissances et IA générative", { placeholder: "sous" });
  texte(s, "Réalisé par : BAID Yahya et BOUKA Wenn", { x: 0.9, y: 5.0, w: 11.5, h: 0.45, fontSize: 18, align: "center" });
  texte(s, "Encadré par : Pr. Mohammed MESTARI", { x: 0.9, y: 5.45, w: 11.5, h: 0.45, fontSize: 18, align: "center" });
  texte(s, "Année universitaire 2026–2027", { x: 0.9, y: 6.4, w: 11.5, h: 0.4, fontSize: 14, color: H.accent6, align: "center" });
  s.addNotes("Bonjour. On va vous présenter notre projet de fin d'année : un tuteur qui aide un débutant à apprendre Python. Il choisit les exercices à sa place, corrige son code et répond à ses questions en citant le tutoriel officiel.");
}

// 2. Plan
{
  const s = diapo("Plan", "On commence par le problème, ensuite on montre l'application du point de vue de l'élève, puis ce qu'il y a derrière, on présente ce qu'on a mesuré et ses limites, et on termine par une démonstration en vidéo.");
  const plan = ["Contexte et problématique", "L'application vue par l'apprenant", "Comment le tuteur décide", "L'assistant et l'application mobile", "Architecture", "Résultats et limites", "Conclusion", "Démonstration"];
  s.addText(plan.map((p, i) => ({ text: p, options: { bullet: { type: "number" }, breakLine: i < plan.length - 1 } })),
    { isTextBox: true, x: 1.2, y: 1.5, w: 8, h: 5, fontSize: 22, color: H.dk1, paraSpaceAfter: 14, valign: "top" });
}

// 3. Contexte
{
  const s = diapo("Contexte : apprendre Python seul", "Quand on apprend seul, le problème n'est pas de trouver des exercices, il y en a partout. C'est de savoir lequel faire, et d'avoir de l'aide sans qu'on vous donne la réponse. Un chatbot répond à tout, mais il peut se tromper et il donne souvent directement la solution.");
  puces(s, [
    "Les exercices ne manquent pas, mais personne ne dit lequel faire ensuite",
    "Un exercice trop dur décourage, un exercice trop facile n'apprend rien",
    "Les chatbots (IA générative) répondent à tout, mais :",
    ["ils peuvent inventer une réponse ou une source", true],
    ["ils donnent souvent directement la solution", true],
    ["ils ne savent pas ce que l'élève maîtrise déjà", true],
  ], { x: 0.6, y: 1.5, w: 7.4, h: 5.2 });
  const r = image(s, CAP("c05_exercice.png"), 8.3, 1.6, 4.4);
  legende(s, "Un exercice dans notre tuteur", r);
}

// 4. Problématique
{
  const s = diapo("Problématique et objectifs", "La question vient du sujet donné par notre encadrant. On l'a découpée en deux hypothèses qu'on a essayé de tester : H1 sur la personnalisation, H2 sur le fait de s'appuyer sur un document fiable.");
  s.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 1.45, w: 12.1, h: 1.15, fill: { color: "EAF5EE" }, line: { color: "EAF5EE" } });
  texte(s, "Tenir compte de ce que l'apprenant sait déjà rend-il les réponses du tuteur plus pertinentes et plus fiables qu'une IA générative qui ne le connaît pas ?",
    { x: 0.85, y: 1.55, w: 11.6, h: 0.95, fontSize: 20, italic: true, color: H.dk2, valign: "middle" });
  texte(s, "Deux hypothèses", { x: 0.6, y: 2.9, w: 5.8, h: 0.45, fontSize: 20, bold: true, color: H.dk2 });
  puces(s, ["H1 : suivre le niveau de l'élève permet de mieux choisir ses exercices", "H2 : s'appuyer sur le tutoriel officiel rend l'aide plus sûre (sources citées, pas de solution donnée)"],
    { x: 0.6, y: 3.4, w: 5.8, h: 3.2, fontSize: 17 });
  texte(s, "Ce qu'on a construit", { x: 6.9, y: 2.9, w: 5.8, h: 0.45, fontSize: 20, bold: true, color: H.dk2 });
  puces(s, ["Un suivi du niveau, compétence par compétence", "Un choix de l'exercice suivant, avec une explication", "Un assistant qui répond à partir du tutoriel", "Une application web et une application mobile"],
    { x: 6.9, y: 3.4, w: 5.8, h: 3.2, fontSize: 17 });
}

// 5. Ce que fait l'apprenant
nouvelleSection("L'application");
{
  const s = diapo("Ce que l'apprenant peut faire", "Il n'y a qu'un utilisateur : l'apprenant. Il n'y a pas d'espace enseignant. Le point important : voir la correction est possible, mais l'exercice ne compte plus et il faut réussir un exercice similaire.");
  image(s, FIG("cas_utilisation.png"), 0.6, 1.35, 8.2, 5.4, false);
  puces(s, ["Un seul acteur : l'apprenant", "Il travaille, se fait corriger, demande de l'aide", "Voir la correction est permis, mais l'exercice n'est plus compté : il faut réussir une variante", "L'aide ne change jamais son niveau estimé"],
    { x: 9.1, y: 1.6, w: 3.7, h: 5.0, fontSize: 16 });
}

// 6. La logique
{
  const s = diapo("La logique de l'application", "C'est le cœur du projet. Le tuteur propose un exercice, l'élève écrit son code, on le corrige automatiquement, et selon le résultat on met à jour son niveau sur la compétence. Tant que la compétence n'est pas finie, on reste dessus. S'il bloque, il peut réessayer, demander de l'aide, ou voir la correction et refaire un exercice similaire.");
  image(s, FIG("parcours_apprenant.png"), 0.6, 1.25, 7.6, 5.55, false);
  puces(s, ["Le tuteur choisit l'exercice et dit pourquoi", "Le code est corrigé par des tests, sur le serveur", "Chaque réponse fait monter ou baisser le niveau estimé", "On finit une compétence avant de passer à la suivante, sauf si l'élève choisit un objectif"],
    { x: 8.7, y: 1.6, w: 4.1, h: 5.0, fontSize: 16 });
}

// 8. Parcours (1)
{
  const s = diapo("1. Arriver et commencer", "L'élève crée un compte avec un pseudonyme, sans adresse e-mail. L'accueil lui propose directement le prochain défi. Avant une nouvelle notion, il voit un petit cours tiré du tutoriel officiel, qu'il peut passer.");
  const a = image(s, CAP("c03_accueil.png"), 0.6, 1.4, 5.95, 4.6);
  legende(s, "L'accueil propose le prochain défi", a);
  const b = image(s, CAP("c04_mini_cours.png"), 6.75, 1.4, 5.95, 4.6);
  legende(s, "Un mini-cours avant la notion", b);
}

// 9. Parcours (2)
{
  const s = diapo("2. Faire l'exercice et être corrigé", "L'élève écrit son code et clique sur Soumettre. Le serveur lance les tests dans un processus isolé, avec une limite de temps et de mémoire. Il reçoit le verdict, et on lui montre comment son niveau estimé a bougé. Le bouton « Pourquoi cet exercice ? » explique le choix du tuteur.");
  const a = image(s, CAP("c06_resultat.png"), 0.6, 1.4, 7.4, 5.1);
  legende(s, "Verdict et niveau estimé avant / après", a);
  puces(s, ["Le code est testé sur le serveur, jamais chez l'élève", "Réussi : le niveau monte ; raté : il baisse", "« Pourquoi cet exercice ? » explique le choix"],
    { x: 8.4, y: 1.6, w: 4.4, h: 4.8, fontSize: 17 });
}

// 10. Parcours (3)
{
  const s = diapo("3. Quand l'élève est bloqué", "Deux solutions. L'assistant, qui répond avec des extraits du tutoriel et cite la section. Ou la correction : il la voit, mais l'exercice ne compte plus, et il doit réussir un exercice similaire pour valider la notion.");
  const a = image(s, CAP("c09_assistant.png"), 0.6, 1.4, 5.95, 4.6);
  legende(s, "L'assistant répond et cite le tutoriel", a);
  const b = image(s, CAP("c08_correction.png"), 6.75, 1.4, 5.95, 4.6);
  legende(s, "La correction, puis un exercice similaire", b);
}

// 11. Comment il estime le niveau
nouvelleSection("Comment le tuteur décide");
{
  const s = diapo("Comment le tuteur estime le niveau", "On utilise BKT, un modèle classique. Pour chaque compétence, il garde une probabilité que l'élève la maîtrise. Une bonne réponse la fait monter, une mauvaise la fait baisser, en tenant compte du fait qu'on peut deviner ou se tromper par inattention. On a aussi testé un réseau de neurones (DKT) : il prédit mieux, mais on ne peut pas expliquer ses choix compétence par compétence, donc on a gardé BKT.");
  puces(s, [
    "Pour chaque compétence : une probabilité de maîtrise (modèle BKT)",
    "Bonne réponse : elle monte ; mauvaise réponse : elle baisse",
    "Le modèle tient compte du hasard (deviner, faire une erreur d'inattention)",
    "À 95 %, la compétence est déclarée maîtrisée",
    "C'est une estimation, pas une note : on l'affiche comme telle",
  ], { x: 0.6, y: 1.5, w: 6.2, h: 5.2, fontSize: 17 });
  const a = image(s, CAP("c10_progression.png"), 7.1, 1.45, 5.6, 4.9);
  legende(s, "La carte des compétences de l'élève", a);
}

// 12. Comment il choisit
{
  const s = diapo("Comment le tuteur choisit l'exercice suivant", "On a comparé trois façons de choisir. P0 choisit au hasard, P1 prend la compétence la plus faible, P2 combine trois critères : ce qui reste à apprendre, si les bases sont acquises, et éviter de répéter un échec. On a écrit dix situations types avant de coder, avec la décision qu'un enseignant prendrait : P2 les respecte toutes.");
  texte(s, "Pour chaque compétence, P2 regarde trois choses :", { x: 0.6, y: 1.45, w: 6.4, h: 0.5, fontSize: 18, bold: true });
  puces(s, [
    "ce qui reste à apprendre (niveau encore bas)",
    "si les bases nécessaires sont acquises (prérequis)",
    "si l'élève n'est pas en train d'échouer en boucle",
    "Puis il choisit un exercice de difficulté adaptée",
  ], { x: 0.6, y: 2.0, w: 6.4, h: 2.6, fontSize: 17 });
  texte(s, "10 situations types écrites avant le code : P2 en respecte 10, P1 en respecte 8, le hasard (P0) 1.", { x: 0.6, y: 4.9, w: 6.4, h: 1.2, fontSize: 17, color: H.dk2, bold: true });
  const a = image(s, FIG("graphe_prerequis.png"), 7.4, 1.4, 5.3, 4.9);
  legende(s, "Les 20 compétences et leurs prérequis", a);
}

// 13. Assistant
nouvelleSection("Assistant et mobile");
{
  const s = diapo("L'assistant", "L'assistant ne génère pas de texte libre : il cherche dans le tutoriel officiel le passage qui répond, et il en donne un extrait avec la référence. S'il ne trouve rien d'assez proche, il le dit. Et un filtre vérifie qu'il ne renvoie jamais une ligne de la solution d'un exercice.");
  const etapes = ["Question de l'élève", "Recherche dans le tutoriel officiel", "Extrait cité, ou « je ne sais pas »", "Filtre : aucune ligne de solution"];
  etapes.forEach((t, i) => {
    const x = 0.6 + i * 3.1;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.6, w: 2.7, h: 1.2, fill: { color: "EAF5EE" }, line: { color: H.accent1, width: 1 } });
    texte(s, t, { x: x + 0.1, y: 1.65, w: 2.5, h: 1.1, fontSize: 16, align: "center", valign: "middle" });
    if (i < etapes.length - 1) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.75, y: 2.05, w: 0.3, h: 0.3, fill: { color: H.accent6 }, line: { color: H.accent6 } });
  });
  puces(s, [
    "Quatre niveaux d'aide : rappel, indice, explication, correction",
    "Chaque réponse cite la section du tutoriel d'où elle vient",
    "L'aide ne modifie ni le niveau estimé ni le choix des exercices",
    "Tout tourne sur notre machine : aucune question n'est envoyée à un service externe",
  ], { x: 0.6, y: 3.3, w: 12.1, h: 3.3, fontSize: 18 });
}

// 14. Mobile
{
  const s = diapo("L'application mobile", "On a aussi fait une application mobile avec Expo et React Native. Elle reprend les mêmes écrans et réutilise le code du web : les textes, les règles et les appels au serveur. Les captures sont les écrans de l'application au format téléphone. C'est un prototype : elle parle au serveur en HTTP, sur le Wi-Fi local.");
  const ecrans = [["m02_accueil.png", "Accueil"], ["m03_exercice.png", "Exercice"], ["m06_progression.png", "Progression"], ["m08_sombre.png", "Thème sombre"]];
  ecrans.forEach(([f, l], i) => {
    const r = image(s, CAP(f), 0.6 + i * 2.15, 1.35, 1.95);
    legende(s, l, r);
  });
  puces(s, ["Mêmes écrans que le web, en quatre onglets", "Code partagé avec le web", "Touches rapides pour écrire du Python au clavier du téléphone", "Testée (7 / 7), paquet Android construit"],
    { x: 9.3, y: 1.5, w: 3.5, h: 5.0, fontSize: 16 });
}

// 15. Architecture
nouvelleSection("Architecture et résultats");
{
  const s = diapo("Architecture", "Le web et le mobile ne contiennent pas la logique : ils appellent le serveur. Le serveur, en Python avec FastAPI, contient le suivi, le choix des exercices, la correction et l'assistant. Les données sont dans PostgreSQL. Les tests et les solutions ne sont jamais envoyés au navigateur.");
  image(s, FIG("architecture.png"), 0.6, 1.4, 8.2, 5.3, false);
  puces(s, ["Web (React) et mobile (Expo) appellent la même API", "Serveur Python (FastAPI) : toute la logique", "Code de l'élève exécuté à part, 5 s et 256 Mo maximum", "Données dans PostgreSQL"],
    { x: 9.1, y: 1.6, w: 3.7, h: 5.0, fontSize: 16 });
}

// 16. Résultats
{
  const s = diapo("Ce qu'on a mesuré", "On a évalué chaque partie séparément, avec des critères fixés avant de coder. Attention : aucune de ces mesures n'a été faite avec de vrais élèves. Le suivi est évalué sur des données publiques de mathématiques, faute de données en Python.");
  const entete = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: H.accent1 } } });
  const lignes = [
    [entete("Partie"), entete("Ce qu'on a testé"), entete("Résultat")],
    ["Suivi du niveau", "Prédire la réponse suivante d'élèves jamais vus (données publiques, maths)", "BKT : AUC 0,717 ; DKT, meilleur : 0,755"],
    ["Choix de l'exercice", "10 situations types écrites avant le code", "P2 : 10 / 10 (hasard : 1 / 10)"],
    ["Choix de l'exercice", "Élèves simulés, 150 étapes", "Aucune politique ne mène à la maîtrise"],
    ["Assistant", "Questions jamais vues pendant le réglage", "Bonne section trouvée 16 fois sur 27"],
    ["Assistant", "1 112 demandes construites à partir des solutions", "Aucune ligne de solution donnée"],
  ];
  s.addTable(lignes, { x: 0.6, y: 1.45, w: 12.1, colW: [2.6, 5.6, 3.9], fontSize: 15, color: H.dk1, border: { type: "solid", pt: 0.75, color: "BFBFBF" }, rowH: 0.62, valign: "middle", margin: 0.08 });
  texte(s, "Aucune de ces mesures n'a été faite avec de vrais élèves.", { x: 0.6, y: 5.9, w: 12.1, h: 0.5, fontSize: 18, bold: true, color: H.accent4 });
}

// 17. Limites
{
  const s = diapo("Limites", "On préfère être clairs sur ce qu'on n'a pas montré. Le résultat le plus important est négatif : en simulation, le tuteur croit trop vite qu'une compétence est maîtrisée. On a essayé trois corrections, aucune n'a suffi.");
  puces(s, [
    "Aucun gain d'apprentissage démontré : aucun vrai élève n'a utilisé le tuteur",
    "En simulation, le tuteur déclare trop tôt des compétences maîtrisées ; trois correctifs essayés, aucun n'a suffi",
    "L'assistant ne retrouve pas toujours la bonne section, et s'abstient mal hors du tutoriel",
    "On n'a pas comparé l'assistant à un chatbot libre (machine pas assez puissante)",
    "Exercices et graphe des prérequis pas encore relus par l'encadrant",
  ], { x: 0.6, y: 1.5, w: 12.1, h: 5.2, fontSize: 19 });
}

// 18. Conclusion
nouvelleSection("Conclusion");
{
  const s = diapo("Conclusion et perspectives", "Pour conclure : on a un tuteur complet et utilisable, sur le web et sur téléphone. H1 n'est vérifiée qu'en partie, et H2 l'est pour la fiabilité des sources. La suite logique, c'est de le tester avec de vrais élèves.");
  texte(s, "Bilan", { x: 0.6, y: 1.45, w: 5.9, h: 0.45, fontSize: 20, bold: true, color: H.dk2 });
  puces(s, ["Un tuteur qui marche, sur le web et sur téléphone", "H1 : le choix personnalisé respecte les situations types, mais ne mène pas à la maîtrise en simulation", "H2 : l'aide cite toujours ses sources et ne donne pas la solution"],
    { x: 0.6, y: 2.0, w: 5.9, h: 4.6, fontSize: 17 });
  texte(s, "Suite", { x: 6.9, y: 1.45, w: 5.8, h: 0.45, fontSize: 20, bold: true, color: H.dk2 });
  puces(s, ["Tester avec de vrais élèves, volontaires et informés", "Mieux décider quand une compétence est maîtrisée", "Ajouter un espace enseignant", "Sécuriser le serveur (HTTPS, exécution en conteneur)"],
    { x: 6.9, y: 2.0, w: 5.8, h: 4.6, fontSize: 17 });
}

// 19. Démonstration (vidéo), en fin de présentation
{
  const s = diapo("Démonstration", "Pour finir, on vous montre le tuteur en vidéo : environ quatre minutes et demie, sans son, avec des légendes. On la commente en direct, en reprenant le parcours qu'on vient de présenter.");
  if (fs.existsSync(VIDEO)) {
    s.addMedia({ type: "video", path: VIDEO, cover: "data:image/png;base64," + fs.readFileSync(CAP("c03_accueil.png")).toString("base64"), x: 1.9, y: 1.3, w: 9.5, h: 5.28 });
  } else {
    image(s, CAP("c03_accueil.png"), 1.9, 1.3, 9.5, 5.3);
  }
}

// 20. Merci
{
  n += 1;
  const s = pres.addSlide({ masterName: "TITRE", sectionTitle: section });
  s.addImage({ path: LOGO, x: 0.6, y: 0.45, w: (0.95 * lw) / lh, h: 0.95 });
  s.addText("Merci de votre attention", { placeholder: "titre" });
  s.addText("Avez-vous des questions ?", { placeholder: "sous" });
  s.addNotes("Merci. On est prêts pour vos questions, et on peut relancer l'application en direct si besoin.");
}

pres.writeFile({ fileName: SORTIE }).then(async () => {
  if (applyTheme) await applyTheme(SORTIE, THEME);
  else console.log("thème non écrit dans le fichier : PowerPoint affichera sa palette par défaut");
  console.log("écrit :", SORTIE, `(${n} diapositives)`);
});
