"""Assistant d'aide (RAG), temps 1 : recherche lexicale dans un corpus approuvé et réponse extractive citée.

Étape RAG-3 (20/12/2026), plan : docs/plan_rag.md. Ce paquet n'importe ni l'API, ni le bac à sable, ni le suivi de
connaissances : il ne peut ni exécuter de code, ni modifier l'estimation BKT, ni la recommandation (expertise S6, Q6).
Modules : corpus (lecture, contrôle, découpage), texte (normalisation), recherche (BM25 et couverture),
garde_fous (contenus protégés de la banque), reponse (composition, citations, abstention).
"""
