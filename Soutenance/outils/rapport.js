// Mise en page du rapport final (docx) à partir de contenu_rapport.js.
// Usage : node rapport.js  -> ../Rapport_final_PFA08.docx
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, ImageRun, Table, TableRow, TableCell,
  WidthType, BorderStyle, ShadingType, LevelFormat, TableOfContents, Header, Footer, PageNumber, PageBreak,
  TabStopType,
} = require("docx");
const contenu = require("./contenu_rapport.js");

const ICI = __dirname;
const LOGO = path.join(ICI, "../figures/logo_emsi.png");
const VERT = "1E8C45";
const GRIS = "555555";
const POLICE = "Calibri";
const LARGEUR = 9072; // A4 (11 906 DXA) moins deux marges de 1 417 DXA (2,5 cm)

function taillePng(fichier) {
  const b = fs.readFileSync(fichier);
  return { l: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}

// Texte avec **gras**, *italique* et `code`.
function runs(texte, base = {}) {
  const morceaux = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  let dernier = 0, m;
  while ((m = re.exec(texte))) {
    if (m.index > dernier) morceaux.push(new TextRun({ text: texte.slice(dernier, m.index), ...base }));
    const t = m[0];
    if (t.startsWith("**")) morceaux.push(new TextRun({ ...base, text: t.slice(2, -2), bold: true }));
    else if (t.startsWith("`")) morceaux.push(new TextRun({ ...base, text: t.slice(1, -1), font: "Consolas", size: 19 }));
    else morceaux.push(new TextRun({ ...base, text: t.slice(1, -1), italics: true }));
    dernier = m.index + t.length;
  }
  if (dernier < texte.length) morceaux.push(new TextRun({ text: texte.slice(dernier), ...base }));
  return morceaux;
}

const bord = { style: BorderStyle.SINGLE, size: 4, color: "BFBFBF" };
const bords = { top: bord, bottom: bord, left: bord, right: bord };

function tableau(entetes, lignes, brutes) {
  const somme = brutes.reduce((a, b) => a + b, 0);
  const largeurs = brutes.map((l) => Math.floor((l * LARGEUR) / somme));
  largeurs[largeurs.length - 1] += LARGEUR - largeurs.reduce((a, b) => a + b, 0);
  const cellule = (texte, i, entete) => new TableCell({
    width: { size: largeurs[i], type: WidthType.DXA },
    borders: bords,
    shading: entete ? { fill: "E3F1E8", type: ShadingType.CLEAR } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: [new Paragraph({ spacing: { after: 0 }, children: runs(texte, entete ? { size: 20, bold: true } : { size: 20 }) })],
  });
  return new Table({
    width: { size: largeurs.reduce((a, b) => a + b, 0), type: WidthType.DXA },
    columnWidths: largeurs,
    rows: [
      new TableRow({ tableHeader: true, cantSplit: true, children: entetes.map((e, i) => cellule(e, i, true)) }),
      ...lignes.map((l) => new TableRow({ cantSplit: true, children: l.map((e, i) => cellule(e, i, false)) })),
    ],
  });
}

let numFigure = 0, numTableau = 0;
function legende(texte) {
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 60, after: 240 },
    children: [new TextRun({ text: texte, italics: true, size: 19, color: GRIS })] });
}

function figure(fichier, titre, largeurCm) {
  if (!fs.existsSync(fichier)) {
    console.warn("Figure absente :", fichier);
    return [new Paragraph({ children: [new TextRun({ text: `[Figure manquante : ${path.basename(fichier)}]`, color: "C00000" })] })];
  }
  const { l, h } = taillePng(fichier);
  const largeur = Math.round((largeurCm / 2.54) * 96);
  const hauteur = Math.round((largeur * h) / l);
  numFigure += 1;
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 0 }, keepNext: true,
      children: [new ImageRun({ type: "png", data: fs.readFileSync(fichier), transformation: { width: largeur, height: hauteur },
        altText: { title: titre, description: titre, name: path.basename(fichier) } })] }),
    legende(`Figure ${numFigure} : ${titre}`),
  ];
}

function bloc([type, a, b, c, d]) {
  switch (type) {
    case "h1": return [new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new TextRun(a)] })];
    case "h2": return [new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(a)] })];
    case "p": return [new Paragraph({ alignment: AlignmentType.JUSTIFIED, children: runs(a) })];
    case "puces": return a.map((t) => new Paragraph({ numbering: { reference: "puces", level: 0 }, alignment: AlignmentType.JUSTIFIED, children: runs(t) }));
    case "biblio": return a.map((t) => new Paragraph({ indent: { left: 567, hanging: 567 }, children: runs(t) }));
    case "encadre": return [new Paragraph({
      border: { left: { style: BorderStyle.SINGLE, size: 18, color: VERT, space: 8 } },
      shading: { fill: "F2F8F4", type: ShadingType.CLEAR }, indent: { left: 200 }, spacing: { before: 120, after: 200 },
      children: runs(a, { italics: true }) })];
    case "code": return a.split("\n").map((ligne, i, tout) => new Paragraph({
      shading: { fill: "F4F4F4", type: ShadingType.CLEAR }, spacing: { before: i === 0 ? 120 : 0, after: i === tout.length - 1 ? 200 : 0, line: 260 },
      indent: { left: 200 }, children: [new TextRun({ text: ligne || " ", font: "Consolas", size: 18 })] }));
    case "table": numTableau += 1; return [new Paragraph({ keepNext: true, spacing: { before: 160, after: 80 },
      children: [new TextRun({ text: `Tableau ${numTableau} : ${d}`, italics: true, size: 19, color: GRIS })] }), tableau(a, b, c), new Paragraph({ spacing: { after: 120 }, children: [] })];
    case "figure": return figure(a, b, c);
    default: throw new Error("bloc inconnu : " + type);
  }
}

// Page de garde
const logo = taillePng(LOGO);
const largeurLogo = 400;
const garde = [
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 400 },
    children: [new ImageRun({ type: "png", data: fs.readFileSync(LOGO), transformation: { width: largeurLogo, height: Math.round((largeurLogo * logo.h) / logo.l) },
      altText: { title: "Logo de l'EMSI", description: "Logo de l'École Marocaine des Sciences de l'Ingénieur", name: "logo_emsi" } })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 }, children: [new TextRun({ text: "Projet de fin d'année", size: 28, color: GRIS })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 1200 }, children: [new TextRun({ text: "Année universitaire 2026–2027", size: 24, color: GRIS })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 },
    border: { top: { style: BorderStyle.SINGLE, size: 12, color: VERT, space: 12 }, bottom: { style: BorderStyle.SINGLE, size: 12, color: VERT, space: 12 } },
    children: [new TextRun({ text: "Tuteur pédagogique intelligent pour l'apprentissage de Python", bold: true, size: 40, color: VERT, font: POLICE })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 1600 },
    children: [new TextRun({ text: "Suivi des connaissances, recommandation d'exercices et assistant fondé sur le tutoriel officiel", size: 24, italics: true })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 }, children: [new TextRun({ text: "Réalisé par", size: 22, color: GRIS })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 400 }, children: [new TextRun({ text: "BAID Yahya  ·  BOUKA Wenn", bold: true, size: 26 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 }, children: [new TextRun({ text: "Encadré par", size: 22, color: GRIS })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 400 }, children: [new TextRun({ text: "Pr. Mohammed MESTARI", bold: true, size: 26 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "PFA 08 · École Marocaine des Sciences de l'Ingénieur", size: 20, color: GRIS })] }),
];

// Pages liminaires : remerciements, résumé, abstract, sommaire
const titreLiminaire = (t) => new Paragraph({ style: "TitreLiminaire", pageBreakBefore: true, children: [new TextRun(t)] });
const para = (t) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, children: runs(t) });
const liminaires = [
  titreLiminaire("Remerciements"),
  para("Nous remercions le Pr. Mohammed MESTARI pour son encadrement, ses recommandations et ses expertises, qui ont orienté la méthode de ce projet à chaque jalon."),
  para("Nous remercions également l'équipe pédagogique de l'EMSI pour le cadre de travail offert pendant ce projet de fin d'année."),
  titreLiminaire("Résumé"),
  para("Ce projet construit un tuteur pédagogique intelligent pour l'apprentissage de Python. Le suivi des connaissances est évalué sur le jeu public ASSISTments 2009-2010 : un réseau récurrent (DKT) atteint une AUC de 0,755 sur des élèves jamais vus, soit +0,042 sur la meilleure référence, alors que BKT atteint 0,717. Le démonstrateur utilise BKT, dont l'estimation s'explique compétence par compétence."),
  para("La politique de recommandation P2 respecte les dix scénarios fixés avant le code, mais aucune politique ne mène un apprenant simulé à la maîtrise : BKT surestime la maîtrise. Deux correctifs évalués sous protocole scellé sont jugés inefficace et partiel, et une règle de maîtrise sans estimation est jugée nuisible."),
  para("Le démonstrateur comprend une API FastAPI, une interface web React et une application mobile Expo. Un assistant cite le tutoriel officiel de Python, s'abstient hors de ce corpus et ne donne jamais la solution d'un exercice. Aucun gain d'apprentissage n'est démontré : aucun élève réel n'a utilisé le tuteur."),
  new Paragraph({ spacing: { before: 200 }, children: runs("**Mots-clés :** tuteur intelligent, suivi des connaissances, BKT, DKT, recommandation, RAG, Python.") }),
  titreLiminaire("Abstract"),
  para("This project builds an intelligent tutoring system for learning Python. Knowledge tracing is evaluated on the public ASSISTments 2009-2010 dataset: a recurrent network (DKT) reaches an AUC of 0.755 on unseen students, +0.042 over the best baseline, while BKT reaches 0.717. The demonstrator relies on BKT, whose estimates can be explained skill by skill."),
  para("The P2 recommendation policy satisfies all ten scenarios fixed before coding, but no policy leads a simulated learner to mastery, because BKT overestimates mastery. Two fixes evaluated under a pre-registered protocol were rated ineffective and partial, and a mastery rule without estimation was rated harmful."),
  para("The demonstrator includes a FastAPI backend, a React web interface and an Expo mobile app. An assistant quotes the official Python tutorial, abstains outside this corpus and never reveals an exercise's solution. No learning gain is demonstrated: no real student has used the tutor."),
  new Paragraph({ spacing: { before: 200 }, children: runs("**Keywords:** intelligent tutoring system, knowledge tracing, BKT, DKT, recommendation, RAG, Python.") }),
  titreLiminaire("Sommaire"),
  new TableOfContents("Sommaire", { hyperlink: true, headingStyleRange: "1-2" }),
];

const corps = contenu.flatMap(bloc);

const doc = new Document({
  creator: "BAID Yahya, BOUKA Wenn",
  title: "Rapport final – PFA 08 – Tuteur pédagogique intelligent",
  styles: {
    default: { document: { run: { font: POLICE, size: 22 }, paragraph: { spacing: { after: 140, line: 300 } } } },
    paragraphStyles: [
      { id: "TitreLiminaire", name: "Titre liminaire", basedOn: "Normal", next: "Normal",
        run: { font: POLICE, size: 34, bold: true, color: VERT },
        paragraph: { spacing: { before: 0, after: 300 }, keepNext: true,
          border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: VERT, space: 6 } } } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: POLICE, size: 34, bold: true, color: VERT },
        paragraph: { spacing: { before: 0, after: 300 }, keepNext: true, outlineLevel: 0,
          border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: VERT, space: 6 } } } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: POLICE, size: 26, bold: true, color: "222222" },
        paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [{ reference: "puces", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 567, hanging: 283 } } } }] }] },
  features: { updateFields: true },
  sections: [
    { properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1417, bottom: 1417, left: 1417, right: 1417 } } },
      children: garde },
    {
      properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1417, bottom: 1417, left: 1417, right: 1417 } } },
      headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
        border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "BFBFBF", space: 4 } },
        children: [new TextRun({ text: "PFA 08 · Tuteur pédagogique intelligent", size: 18, color: GRIS })] })] }) },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
        children: [new TextRun({ children: [PageNumber.CURRENT], size: 18, color: GRIS })] })] }) },
      children: [...liminaires, ...corps],
    },
  ],
});

Packer.toBuffer(doc).then((b) => {
  const sortie = path.join(ICI, "../Rapport_final_PFA08.docx");
  fs.writeFileSync(sortie, b);
  console.log("écrit :", sortie, `(${numFigure} figures, ${numTableau} tableaux)`);
});
