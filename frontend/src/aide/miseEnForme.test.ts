/**
 * Tests de la mise en forme des réponses de l'assistant (RAG-7 bis et UI-5, 22/12/2026) : sections, paragraphes
 * recomposés, exemples de code (y compris la première ligne désindentée par le backend), listes, code en ligne.
 */
import { describe, expect, it } from "vitest";

import { decouperEnLigne, decouperReponse, lireReference } from "./miseEnForme";

describe("decouperReponse", () => {
  it("reconnaît l'en-tête d'un extrait", () => {
    expect(decouperReponse("« Générateurs » (classes#9.9)\nTexte.")).toEqual([
      { genre: "section", titre: "Générateurs", reference: "classes#9.9" },
      { genre: "paragraphe", texte: "Texte." },
    ]);
  });

  it("recompose un paragraphe coupé en plusieurs lignes", () => {
    expect(decouperReponse("Les générateurs sont\ndes outils  simples.")).toEqual([
      { genre: "paragraphe", texte: "Les générateurs sont des outils simples." },
    ]);
  });

  it("rend sa première ligne à un exemple de code et garde l'indentation relative", () => {
    const texte = "def reverse(data):\n       for i in data:\n           yield i\n\n   >>> list(reverse('ab'))\n   ['b', 'a']";
    expect(decouperReponse(texte)).toEqual([
      { genre: "code", texte: "def reverse(data):\n    for i in data:\n        yield i\n\n>>> list(reverse('ab'))\n['b', 'a']" },
    ]);
  });

  it("traite une invite >>> seule comme du code", () => {
    expect(decouperReponse(">>> 1 + 1")).toEqual([{ genre: "code", texte: ">>> 1 + 1" }]);
  });

  it("reconnaît une liste à puces et ses lignes de suite", () => {
    expect(decouperReponse("* un élément\n  qui continue\n* deux")).toEqual([
      { genre: "liste", elements: ["un élément qui continue", "deux"] },
    ]);
  });
});

describe("decouperEnLigne", () => {
  it("sépare le code en ligne et les accents du texte", () => {
    expect(decouperEnLigne('l\'instruction "yield" et les *générateurs*')).toEqual([
      { genre: "texte", texte: "l'instruction " },
      { genre: "code", texte: "yield" },
      { genre: "texte", texte: " et les " },
      { genre: "accent", texte: "générateurs" },
    ]);
  });

  it("garde un texte sans marque tel quel", () => {
    expect(decouperEnLigne("rien à signaler")).toEqual([{ genre: "texte", texte: "rien à signaler" }]);
  });
});

describe("lireReference", () => {
  it("sépare le fichier et la section", () => {
    expect(lireReference("controlflow#4.9.1")).toEqual({ fichier: "controlflow", section: "4.9.1" });
    expect(lireReference("appetite")).toEqual({ fichier: "appetite", section: "" });
  });
});
