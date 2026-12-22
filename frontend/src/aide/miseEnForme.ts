/**
 * Mise en forme de la réponse du panneau d'aide (RAG-7 bis, 22/12/2026).
 *
 * Le backend renvoie le texte brut des extraits du tutoriel, au format texte de Sphinx : lignes coupées à
 * 70 caractères, exemples de code indentés de 3 espaces, listes en « * », noms Python entre guillemets droits,
 * chaque extrait précédé de la ligne « « titre » (référence) ». Ce module découpe ce texte en blocs lisibles
 * (section, paragraphe recomposé, code, liste) et chaque paragraphe en morceaux (texte, code en ligne, accent).
 * Le backend retire l'indentation de la première ligne de chaque bloc (strip) : une ligne seule en début de bloc,
 * suivie aussitôt de lignes de code, ou commençant par « >>> », est rendue à l'exemple de code (indentation de
 * premier niveau de Sphinx, 3 espaces). Il ne change pas le contenu : aucun mot n'est ajouté ni retiré, seule la présentation change. Le contrat de
 * l'API (champ « reponse », texte) est inchangé. Fonctions pures, sans React, pour pouvoir les vérifier seules.
 */

/** Bloc d'une réponse mise en forme. */
export type BlocAide =
  | { genre: "section"; titre: string; reference: string }
  | { genre: "paragraphe"; texte: string }
  | { genre: "code"; texte: string }
  | { genre: "liste"; elements: string[] };

/** Morceau d'un paragraphe : texte simple, code en ligne (entre guillemets droits) ou accent (*mot*). */
export interface MorceauEnLigne {
  genre: "texte" | "code" | "accent";
  texte: string;
}

/** En-tête d'extrait écrit par le backend : « titre » (référence). */
const EN_TETE = /^« (.+) » \(([^()]+)\)$/;
/** Début d'un élément de liste. */
const PUCE = /^[*-] /;
/** Indentation minimale d'un exemple de code dans le texte de Sphinx. */
const INDENTATION_CODE = 3;
/** Invite de l'interpréteur interactif, qui ouvre toujours un exemple de code. */
const INVITE = /^(>>>|\.\.\.)( |$)/;

function indentation(ligne: string): number {
  return ligne.length - ligne.trimStart().length;
}

/** Retire l'indentation commune des lignes d'un exemple de code (lignes vides ignorées). */
function desindenter(lignes: string[]): string {
  const retrait = Math.min(...lignes.filter((l) => l.trim() !== "").map(indentation));
  return lignes.map((l) => l.slice(retrait)).join("\n").replace(/\n+$/, "");
}

/** Recompose les lignes coupées d'un paragraphe en une seule ligne (espaces multiples réduits). */
function recomposer(lignes: string[]): string {
  return lignes.map((l) => l.trim()).join(" ").replace(/\s+/g, " ").trim();
}

/** Découpe le texte brut d'une réponse en blocs. */
export function decouperReponse(texte: string): BlocAide[] {
  const blocs: BlocAide[] = [];
  let paragraphe: string[] = [];
  let code: string[] = [];
  let liste: string[][] | null = null;

  const fermerParagraphe = () => {
    if (paragraphe.length === 1 && INVITE.test(paragraphe[0])) {
      code.push(" ".repeat(INDENTATION_CODE) + paragraphe[0]);
      paragraphe = [];
      fermerCode();
      return;
    }
    if (paragraphe.length > 0) blocs.push({ genre: "paragraphe", texte: recomposer(paragraphe) });
    paragraphe = [];
  };
  const fermerCode = () => {
    if (code.some((l) => l.trim() !== "")) blocs.push({ genre: "code", texte: desindenter(code) });
    code = [];
  };
  const fermerListe = () => {
    if (liste) blocs.push({ genre: "liste", elements: liste.map(recomposer) });
    liste = null;
  };
  const toutFermer = () => {
    fermerParagraphe();
    fermerCode();
    fermerListe();
  };

  for (const ligne of texte.replace(/\r\n/g, "\n").split("\n")) {
    const entete = EN_TETE.exec(ligne.trim());
    if (entete && indentation(ligne) === 0) {
      toutFermer();
      blocs.push({ genre: "section", titre: entete[1], reference: entete[2] });
    } else if (ligne.trim() === "") {
      // Une ligne vide termine un paragraphe ou une liste ; dans un exemple de code, elle est gardée
      // (l'exemple peut continuer après elle) et retirée à la fin s'il s'arrête là.
      fermerParagraphe();
      fermerListe();
      if (code.length > 0) code.push("");
    } else if (indentation(ligne) >= INDENTATION_CODE) {
      // Ligne seule juste avant le code, sans ligne vide : c'est la première ligne de l'exemple, désindentée.
      if (paragraphe.length === 1 && code.length === 0) code.push(" ".repeat(INDENTATION_CODE) + paragraphe.pop());
      fermerParagraphe();
      fermerListe();
      code.push(ligne);
    } else if (PUCE.test(ligne)) {
      fermerParagraphe();
      fermerCode();
      liste = liste ?? [];
      liste.push([ligne.replace(PUCE, "")]);
    } else if (liste && indentation(ligne) > 0) {
      liste[liste.length - 1].push(ligne);
    } else if (code.length > 0 && code[code.length - 1] !== "" && INVITE.test(ligne)) {
      code.push(" ".repeat(INDENTATION_CODE) + ligne);
    } else {
      fermerCode();
      fermerListe();
      paragraphe.push(ligne);
    }
  }
  toutFermer();
  return blocs;
}

/** Code en ligne "…", gras **…** ou accent *…* (le texte de Sphinx marque ainsi les noms et les termes). */
const EN_LIGNE = /"([^"\n]{1,80}?)"|\*\*([^*\n]+)\*\*|\*([^*\s][^*\n]*?)\*/g;

/** Découpe un paragraphe en morceaux de texte, de code en ligne et d'accent. */
export function decouperEnLigne(texte: string): MorceauEnLigne[] {
  const morceaux: MorceauEnLigne[] = [];
  let position = 0;
  for (const m of texte.matchAll(EN_LIGNE)) {
    const debut = m.index ?? 0;
    if (debut > position) morceaux.push({ genre: "texte", texte: texte.slice(position, debut) });
    if (m[1] !== undefined) morceaux.push({ genre: "code", texte: m[1] });
    else morceaux.push({ genre: "accent", texte: m[2] ?? m[3] });
    position = debut + m[0].length;
  }
  if (position < texte.length) morceaux.push({ genre: "texte", texte: texte.slice(position) });
  return morceaux;
}

/** Référence d'un passage, « classes#9.9 » -> { fichier: "classes", section: "9.9" }. */
export function lireReference(passageId: string): { fichier: string; section: string } {
  const [fichier, section = ""] = passageId.split("#");
  return { fichier, section };
}
