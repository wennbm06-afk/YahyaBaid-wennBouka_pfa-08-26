// Présentation de soutenance du PFA 08 (pptxgenjs). Usage : node presentation.js -> ../Presentation_PFA08.pptx
// Chiffres repris du rapport final (eux-mêmes tirés du dépôt).
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
// Écriture des couleurs du thème dans le fichier (module externe, facultatif : chemin dans PPTX_APPLY_THEME).
const applyTheme = process.env.PPTX_APPLY_THEME ? require(process.env.PPTX_APPLY_THEME).applyTheme : null;

const ICI = __dirname;
const CAP = (n) => path.join(ICI, "../captures", n);
const FIG = (n) => path.join(ICI, "../figures", n);
const SORTIE = path.join(ICI, "../Presentation_PFA08.pptx");

const THEME = {
  name: "PFA08 EMSI",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2421", lt1: "FFFFFF", dk2: "123824", lt2: "EEF5F0",
    accent1: "1E8C45", accent2: "7A3FC4", accent3: "E5A43A", accent4: "C0392B", accent5: "4F9A78", accent6: "6D6672",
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

// Gabarits
pres.defineSlideMaster({
  title: "TITRE", background: { color: H.dk2 },
  objects: [
    { placeholder: { options: { name: "titre", type: "title", x: 0.8, y: 2.5, w: 11.7, h: 1.6, fontSize: 40, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "top", align: "left" }, text: "" } },
    { placeholder: { options: { name: "sous", type: "body", x: 0.8, y: 4.15, w: 11.7, h: 0.8, fontSize: 20, color: "CDE7D6", valign: "top", align: "left" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENU", background: { color: H.lt1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "titre", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 32, bold: true, color: C.text2, fontFace: THEME.headFontFace, valign: "middle", align: "left" }, text: "" } },
    { text: { text: "PFA 08 · Tuteur pédagogique intelligent · EMSI", options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: H.accent6 } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: H.accent6 },
});

let n = 0;
const diapo = (gabarit, titre, notes) => {
  n += 1;
  const s = pres.addSlide({ masterName: gabarit, sectionTitle: section });
  s.addText(titre, { placeholder: "titre" });
  if (notes) s.addNotes(notes);
  return s;
};
let section = "";
const nouvelleSection = (t) => { section = t; pres.addSection({ title: t }); };

const texte = (s, t, o) => s.addText(t, { isTextBox: true, fontFace: THEME.bodyFontFace, color: H.dk1, fontSize: 16, valign: "top", margin: 0.05, ...o });
const carte = (s, x, y, w, h, fond = H.lt2) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fond }, line: { color: fond }, objectName: "carte" });
const pastille = (s, x, y, t, couleur = H.accent1, d = 0.6) => {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: couleur }, line: { color: couleur } });
  s.addText(t, { isTextBox: true, x, y, w: d, h: d, align: "center", valign: "middle", fontSize: 18, bold: true, color: "FFFFFF", margin: 0 });
};
const image = (s, fichier, x, y, w) => {
  const b = fs.readFileSync(fichier); const l = b.readUInt32BE(16), h = b.readUInt32BE(20);
  s.addImage({ path: fichier, x, y, w, h: (w * h) / l, altText: path.basename(fichier) });
  return (w * h) / l;
};
const chiffre = (s, x, y, w, valeur, libelle, couleur = H.accent1) => {
  texte(s, valeur, { x, y, w, h: 0.95, fontSize: 44, bold: true, color: couleur, fontFace: THEME.headFontFace });
  texte(s, libelle, { x, y: y + 0.95, w, h: 0.7, fontSize: 14, color: H.accent6 });
};

// 1. Titre
nouvelleSection("Introduction");
{
  n += 1;
  const s = pres.addSlide({ masterName: "TITRE", sectionTitle: section });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.8, y: 0.6, w: 4.4, h: 1.25, rectRadius: 0.1, fill: { color: "FFFFFF" }, line: { color: "FFFFFF" } });
  image(s, FIG("logo_emsi.png"), 0.95, 0.72, 4.1);
  s.addText("Tuteur pédagogique intelligent pour l'apprentissage de Python", { placeholder: "titre" });
  s.addText("Suivi des connaissances · recommandation d'exercices · assistant fondé sur le tutoriel officiel", { placeholder: "sous" });
  texte(s, "BAID Yahya · BOUKA Wenn", { x: 0.8, y: 5.4, w: 8, h: 0.45, fontSize: 18, bold: true, color: "FFFFFF" });
  texte(s, "Encadrant : Pr. Mohammed MESTARI · PFA 2026–2027", { x: 0.8, y: 5.85, w: 8, h: 0.4, fontSize: 15, color: "CDE7D6" });
  s.addNotes("Présentation du projet de fin d'année : un tuteur qui estime ce que l'apprenant maîtrise en Python, lui choisit l'exercice suivant en expliquant pourquoi, et l'aide en citant le tutoriel officiel.");
}

// 2. Problématique
{
  const s = diapo("CONTENU", "Problématique", "La question centrale, en trois sous-questions. Chacune a reçu une évaluation propre, avec des critères fixés à l'avance.");
  texte(s, "Peut-on estimer ce qu'un apprenant maîtrise, et s'en servir pour lui proposer l'exercice le plus utile, en expliquant ce choix ?",
    { x: 0.6, y: 1.35, w: 12.1, h: 0.9, fontSize: 20, italic: true, color: H.dk2 });
  const q = [
    ["Prédire", "Quel modèle prédit le mieux la réponse suivante d'un élève jamais vu ?"],
    ["Recommander", "Une politique fondée sur cette estimation mène-t-elle à la maîtrise ?"],
    ["Aider", "Peut-on répondre à une question libre sans inventer ni donner la solution ?"],
  ];
  q.forEach(([t, d], i) => {
    const x = 0.6 + i * 4.1;
    carte(s, x, 2.6, 3.8, 3.6);
    pastille(s, x + 0.35, 2.9, String(i + 1));
    texte(s, t, { x: x + 0.35, y: 3.7, w: 3.2, h: 0.5, fontSize: 22, bold: true, color: H.accent1, fontFace: THEME.headFontFace });
    texte(s, d, { x: x + 0.35, y: 4.3, w: 3.2, h: 1.7, fontSize: 16 });
  });
}

// 3. Démarche
{
  const s = diapo("CONTENU", "Une démarche vérifiable", "Insister sur la méthode : partition par apprenant, protocoles scellés avant le code, une seule évaluation finale, journal des décisions.");
  const regles = [
    ["Partition par apprenant", "Un élève est entièrement dans l'entraînement, la validation ou le test"],
    ["Critères avant le code", "Scénarios, protocoles et jeux d'évaluation versionnés avant l'implémentation"],
    ["Une seule évaluation finale", "La partie test ne sert qu'une fois, sinon elle devient du réglage"],
    ["Journal des décisions", "Chaque choix est daté, justifié et relié à sa preuve"],
  ];
  regles.forEach(([t, d], i) => {
    const x = 0.6 + (i % 2) * 6.15, y = 1.55 + Math.floor(i / 2) * 2.55;
    carte(s, x, y, 5.95, 2.25);
    pastille(s, x + 0.35, y + 0.35, "✓", H.accent5);
    texte(s, t, { x: x + 1.15, y: y + 0.35, w: 4.5, h: 0.55, fontSize: 20, bold: true, color: H.dk2 });
    texte(s, d, { x: x + 1.15, y: y + 0.95, w: 4.5, h: 1.1, fontSize: 16 });
  });
}

// 4. Données
nouvelleSection("Résultats");
{
  const s = diapo("CONTENU", "Données et domaine", "ASSISTments est un jeu public de mathématiques : les résultats mesurent une qualité de prédiction, pas un gain d'apprentissage en Python.");
  chiffre(s, 0.6, 1.6, 3.9, "312 232", "interactions après audit et nettoyage (ASSISTments 2009-2010)");
  chiffre(s, 4.7, 1.6, 3.9, "4 163", "élèves répartis 70 / 15 / 15 par apprenant");
  chiffre(s, 8.8, 1.6, 3.9, "20 · 32", "compétences Python et prérequis typés", H.accent2);
  carte(s, 0.6, 4.2, 12.1, 2.3, "FDF4E3");
  texte(s, "À retenir", { x: 0.95, y: 4.45, w: 11.4, h: 0.5, fontSize: 18, bold: true, color: "8A5A00" });
  texte(s, "Faute de traces publiques en Python, les modèles de suivi sont évalués sur des réponses d'élèves en mathématiques. Le démonstrateur, lui, travaille sur un noyau de 15 compétences Python, avec 45 exercices et 135 variantes.",
    { x: 0.95, y: 5.0, w: 11.4, h: 1.3, fontSize: 16 });
}

// 5. Suivi des connaissances
{
  const s = diapo("CONTENU", "Suivi des connaissances : DKT prédit le mieux", "DKT gagne 0,042 d'AUC sur K0b, avec un intervalle de confiance entièrement positif, stable sur 5 graines. Le démonstrateur garde BKT, explicable compétence par compétence.");
  s.addChart(pres.charts.BAR, [{ name: "AUC (partie test)", labels: ["K0a", "K0b", "BKT", "DKT"], values: [0.622, 0.713, 0.717, 0.755] }], {
    x: 0.6, y: 1.4, w: 7.4, h: 5.3, barDir: "col", chartColors: [H.accent6, H.accent6, H.accent1, H.accent2],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", dataLabelFontSize: 14, dataLabelFontFace: "+mn-lt", dataLabelColor: H.dk1,
    valAxisMinVal: 0.5, valAxisMaxVal: 0.8, valAxisLabelFontSize: 12, catAxisLabelFontSize: 16, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
    catAxisLabelColor: H.dk1, valAxisLabelColor: H.accent6, valGridLine: { color: "E3E3E3", size: 0.75 }, catGridLine: { style: "none" },
    showLegend: false, showTitle: true, title: "AUC sur 625 élèves jamais vus", titleFontSize: 16, titleFontFace: "+mn-lt", titleColor: H.dk1,
  });
  carte(s, 8.4, 1.6, 4.3, 2.2);
  chiffre(s, 8.7, 1.75, 3.8, "+0,042", "d'AUC pour DKT sur K0b, IC 95 % [+0,037 ; +0,047]", H.accent2);
  carte(s, 8.4, 4.1, 4.3, 2.5);
  texte(s, "Choix du démonstrateur : BKT", { x: 8.7, y: 4.3, w: 3.8, h: 0.5, fontSize: 18, bold: true, color: H.dk2 });
  texte(s, "Moins précis, mais son estimation se lit compétence par compétence : chaque recommandation peut être expliquée.", { x: 8.7, y: 4.85, w: 3.8, h: 1.6, fontSize: 15 });
}

// 6. Recommandation
{
  const s = diapo("CONTENU", "Recommandation : P2 respecte tous les scénarios", "Sur les scénarios, P2 fait 10 sur 10. Mais en simulation, aucune politique ne mène à la maîtrise : BKT déclare trop tôt des compétences maîtrisées.");
  carte(s, 0.6, 1.5, 6.4, 2.4);
  texte(s, "Score de P2 pour une compétence c", { x: 0.9, y: 1.7, w: 5.9, h: 0.45, fontSize: 17, bold: true, color: H.dk2 });
  texte(s, "besoin(c) × préparation(c) × diversité(c)", { x: 0.9, y: 2.25, w: 5.9, h: 0.6, fontSize: 22, bold: true, color: H.accent2, fontFace: "Cambria" });
  texte(s, "ce qui reste à apprendre · prérequis acquis · éviter de répéter un échec", { x: 0.9, y: 2.95, w: 5.9, h: 0.8, fontSize: 14, color: H.accent6 });
  s.addChart(pres.charts.BAR, [{ name: "Scénarios respectés sur 10", labels: ["P0", "P1", "P2"], values: [1, 8, 10] }], {
    x: 0.6, y: 4.1, w: 6.4, h: 2.7, barDir: "bar", chartColors: [H.accent6, H.accent3, H.accent1], showValue: true, dataLabelPosition: "outEnd",
    dataLabelFontSize: 14, dataLabelFontFace: "+mn-lt", dataLabelColor: H.dk1, valAxisMaxVal: 11, valAxisMinVal: 0, valAxisHidden: true,
    catAxisLabelFontSize: 15, catAxisLabelFontFace: "+mn-lt", catAxisLabelColor: H.dk1, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: false, showTitle: true, title: "Scénarios écrits avant le code respectés (sur 10)", titleFontSize: 14, titleFontFace: "+mn-lt", titleColor: H.dk1,
  });
  carte(s, 7.4, 1.5, 5.3, 5.3, "FBEAEA");
  texte(s, "Mais en simulation", { x: 7.75, y: 1.75, w: 4.7, h: 0.5, fontSize: 20, bold: true, color: H.accent4 });
  texte(s, "Face à un apprenant simulé indépendant de BKT, aucune politique ne mène à la maîtrise du noyau.", { x: 7.75, y: 2.35, w: 4.7, h: 1.4, fontSize: 17 });
  texte(s, "Cause : BKT déclare trop tôt des compétences maîtrisées (« fausses maîtrises »).", { x: 7.75, y: 3.9, w: 4.7, h: 1.3, fontSize: 17 });
  texte(s, "Résultat négatif assumé : le protocole était scellé avant l'expérience.", { x: 7.75, y: 5.4, w: 4.7, h: 1.1, fontSize: 15, italic: true, color: H.accent6 });
}

// 7. Correctifs
{
  const s = diapo("CONTENU", "Trois correctifs, évalués une seule fois", "Chaque correctif a été évalué une seule fois, sous un protocole scellé avant le code, avec des verdicts fixés à l'avance. Aucun n'est efficace : le démonstrateur reste sur K_ref.");
  const c = [
    ["S6 · (a)", "Preuve sur un exercice difficile", "Inefficace", "Redondant avec les paliers de difficulté de P1 et P2", H.accent6],
    ["S6 · (b)", "A priori prudents (L0, T, G)", "Partiel", "Fausses maîtrises −28 %, pour 50 % visés", H.accent3],
    ["S7", "Règle de réussites espacées, sans estimation", "Nuisible", "Fausses maîtrises +0,67 [IC 98,33 % : +0,42 ; +0,93]", H.accent4],
  ];
  c.forEach(([etape, idee, verdict, detail, coul], i) => {
    const x = 0.6 + i * 4.1;
    carte(s, x, 1.55, 3.8, 4.4);
    texte(s, etape, { x: x + 0.3, y: 1.8, w: 3.2, h: 0.4, fontSize: 14, bold: true, color: H.accent6 });
    texte(s, idee, { x: x + 0.3, y: 2.25, w: 3.2, h: 1.1, fontSize: 18, bold: true, color: H.dk2 });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.3, y: 3.5, w: 2.2, h: 0.6, rectRadius: 0.3, fill: { color: coul }, line: { color: coul } });
    s.addText(verdict, { isTextBox: true, x: x + 0.3, y: 3.5, w: 2.2, h: 0.6, align: "center", valign: "middle", fontSize: 18, bold: true, color: "FFFFFF", margin: 0 });
    texte(s, detail, { x: x + 0.3, y: 4.3, w: 3.2, h: 1.4, fontSize: 15 });
  });
  texte(s, "Conséquence : le démonstrateur reste sur la configuration K_ref de S5, et affiche ses limites à l'apprenant.", { x: 0.6, y: 6.2, w: 12.1, h: 0.6, fontSize: 17, bold: true, color: H.dk2 });
}

// 8. Architecture
nouvelleSection("Démonstrateur");
{
  const s = diapo("CONTENU", "Architecture du démonstrateur", "Le web et le mobile ne parlent au backend que par l'API. L'API ne renvoie jamais les tests ni les solutions, sauf la route de correction demandée explicitement.");
  image(s, FIG("architecture.png"), 0.9, 1.35, 7.6);
  const pts = ["FastAPI : toute la logique côté serveur", "Code exécuté dans un processus isolé (5 s, 256 Mo)", "Comptes : scrypt, sessions de 12 h, appareils visibles", "PostgreSQL : états versionnés, requêtes idempotentes"];
  pts.forEach((p, i) => {
    pastille(s, 8.9, 1.6 + i * 1.3, String(i + 1), H.accent1, 0.5);
    texte(s, p, { x: 9.55, y: 1.55 + i * 1.3, w: 3.3, h: 1.1, fontSize: 15 });
  });
}

// 9. Interface web
{
  const s = diapo("CONTENU", "L'apprenant au travail", "Énoncé, éditeur, verdict et estimation BKT avant/après ; « Pourquoi cet exercice ? » explique le choix du tuteur en mots. Bloqué, l'apprenant voit la correction puis valide sur une variante.");
  const h1 = image(s, CAP("c06_resultat.png"), 0.6, 1.4, 6.0);
  const h2 = image(s, CAP("c10_progression.png"), 6.9, 1.4, 5.8);
  texte(s, "Exercice corrigé : verdict et estimation BKT avant → après", { x: 0.6, y: 1.5 + h1, w: 6.0, h: 0.4, fontSize: 13, color: H.accent6 });
  texte(s, "Carte des compétences : estimation et exercices réussis", { x: 6.9, y: 1.5 + h2, w: 5.8, h: 0.4, fontSize: 13, color: H.accent6 });
  texte(s, "Mini-cours avant chaque exercice · correction puis variante · objectif choisi sur la carte · mode sombre", { x: 0.6, y: 6.4, w: 12.1, h: 0.5, fontSize: 16, bold: true, color: H.dk2 });
}

// 10. Assistant
{
  const s = diapo("CONTENU", "Un assistant qui cite ses sources", "Réponses tirées du tutoriel officiel, toujours citées ; abstention hors corpus ; garde-fou contre toute ligne de solution. La recherche par le sens retrouve 16 questions sur 27 au lieu de 10, mais l'abstention est moins fiable.");
  image(s, CAP("c09_assistant.png"), 0.6, 1.4, 7.2);
  chiffre(s, 8.3, 1.5, 4.4, "10 → 16 / 27", "questions du tutoriel retrouvées (mots seuls → recherche par le sens, jeu v3)", H.accent2);
  chiffre(s, 8.3, 3.35, 4.4, "0", "ligne de solution laissée passer dans les évaluations");
  texte(s, "Limite connue : l'abstention sur une question hors du tutoriel est moins fiable (1 sur 2 pour les questions éloignées).", { x: 8.3, y: 5.3, w: 4.4, h: 1.3, fontSize: 15, italic: true, color: H.accent6 });
}

// 11. Mobile
{
  const s = diapo("CONTENU", "Sur téléphone, avec Expo", "L'application mobile (Expo, React Native) réutilise les textes, les règles et les appels du web sans les recopier : seuls l'adresse de l'API et le client HTTP changent. Quatre onglets : Accueil, Exercice, Progression, Profil ; l'assistant peut rester épinglé d'un onglet à l'autre. Les captures sont les écrans de l'application rendus au format d'un téléphone. Elle reste un prototype : HTTP en clair sur le Wi-Fi local.");
  const ecrans = [["m02_accueil.png", "Accueil : prochain défi"], ["m03_exercice.png", "Exercice : touches rapides"], ["m06_progression.png", "Progression : estimations"], ["m05_assistant_epingle.png", "Assistant épinglé"]];
  ecrans.forEach(([f, l], i) => {
    const x = 0.6 + i * 2.2;
    carte(s, x, 1.35, 2.05, 4.85);
    const h = image(s, CAP(f), x + 0.075, 1.45, 1.9);
    texte(s, l, { x, y: 1.6 + h, w: 2.05, h: 0.45, fontSize: 12, align: "center", color: H.accent6 });
  });
  const pts = ["Code partagé avec le web",
    "Session dans le trousseau chiffré du téléphone ; thème clair ou sombre",
    "Éditeur avec touches rapides : indentation, deux-points, parenthèses",
    "7 / 7 tests réussis, types sans erreur, paquet Android construit",
    "Limite : API en HTTP sur le réseau local, à réserver à un réseau de confiance"];
  s.addText(pts.map((p, i) => ({ text: p, options: { bullet: true, breakLine: i < pts.length - 1 } })),
    { isTextBox: true, x: 9.55, y: 1.45, w: 3.2, h: 5.0, fontSize: 15, color: H.dk1, paraSpaceAfter: 10, valign: "top" });
  texte(s, "Écrans de l'application, rendus au format d'un téléphone", { x: 0.6, y: 6.35, w: 8.6, h: 0.4, fontSize: 12, italic: true, color: H.accent6 });
}

// 12. Tests
{
  const s = diapo("CONTENU", "Tests et reproductibilité", "Les tests vérifient le comportement, pas l'ergonomie : un test passé par un script n'est pas un élève.");
  chiffre(s, 0.6, 1.6, 2.9, "472", "tests du backend réussis (1 échec expliqué)");
  chiffre(s, 3.7, 1.6, 2.9, "60 / 60", "tests de l'interface web");
  chiffre(s, 6.8, 1.6, 2.9, "19 / 19", "contrôles de bout en bout dans un navigateur", H.accent2);
  chiffre(s, 9.9, 1.6, 2.9, "0 écart", "sur 49 appels de l'API rejoués", H.accent5);
  carte(s, 0.6, 4.2, 12.1, 2.3);
  texte(s, "Reproductibilité", { x: 0.95, y: 4.4, w: 11.4, h: 0.5, fontSize: 18, bold: true, color: H.dk2 });
  texte(s, "Archive autonome d'une révision avec inventaire SHA-256 : niveau 1 vérifié. Le niveau 2 (tout recalculer dans un environnement neuf) a été tenté puis abandonné sur notre poste ; le procès-verbal n'est pas signé.",
    { x: 0.95, y: 4.95, w: 11.4, h: 1.4, fontSize: 16 });
}

// 13. Bilan
nouvelleSection("Conclusion");
{
  const s = diapo("CONTENU", "Bilan", "Séparer ce qui est mesuré de ce qui reste une hypothèse.");
  carte(s, 0.6, 1.5, 5.95, 5.1, "E8F4EC");
  carte(s, 6.75, 1.5, 5.95, 5.1, "F7EDED");
  texte(s, "Ce que le projet montre", { x: 0.95, y: 1.75, w: 5.3, h: 0.5, fontSize: 20, bold: true, color: H.accent1 });
  texte(s, "Ce qu'il ne montre pas", { x: 7.1, y: 1.75, w: 5.3, h: 0.5, fontSize: 20, bold: true, color: H.accent4 });
  const oui = ["DKT prédit mieux, de façon stable et reproductible", "P2 respecte tous les scénarios écrits à l'avance", "Un tuteur utilisable sur le web et sur téléphone", "Un assistant qui cite toujours ses sources"];
  const non = ["Aucun gain d'apprentissage : aucun élève réel", "Aucune politique ne mène l'apprenant simulé à la maîtrise", "Qualité pédagogique des exercices non relue", "Rejeu complet et procès-verbal non aboutis"];
  const liste = (l, x) => s.addText(l.map((p, i) => ({ text: p, options: { bullet: true, breakLine: i < l.length - 1 } })),
    { isTextBox: true, x, y: 2.5, w: 5.3, h: 3.9, fontSize: 20, color: H.dk1, paraSpaceAfter: 18, valign: "top" });
  liste(oui, 0.95); liste(non, 7.1);
}

// 14. Perspectives et remerciements
{
  n += 1;
  const s = pres.addSlide({ masterName: "TITRE", sectionTitle: section });
  s.addText("Merci de votre attention", { placeholder: "titre" });
  s.addText("Suites possibles : traces réelles d'apprenants en Python (avec consentement), décision de maîtrise tenant compte de l'oubli, bac à sable conteneur et HTTPS.", { placeholder: "sous" });
  texte(s, "Questions ?", { x: 0.8, y: 5.6, w: 6, h: 0.6, fontSize: 24, bold: true, color: "FFFFFF" });
  s.addNotes("Ouvrir sur la suite : la prochaine étape utile n'est pas un nouveau réglage, mais des traces réelles d'apprenants en Python, recueillies avec consentement.");
}

pres.writeFile({ fileName: SORTIE }).then(async () => {
  if (applyTheme) await applyTheme(SORTIE, THEME);
  else console.log("thème non écrit dans le fichier : PowerPoint affichera sa palette par défaut");
  console.log("écrit :", SORTIE, `(${n} diapositives)`);
});
