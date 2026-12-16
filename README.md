# Assistant IA – Finance, Comptabilité & Fiscalité (Maroc)

Application Streamlit de questions-réponses documentaires. Le système combine extraction PDF, chunking, embeddings multilingues, recherche FAISS + BM25, fusion RRF, reclassement Cross-Encoder et génération via OpenRouter.

## Fonctionnalités
- Questions de fiscalité marocaine, comptabilité et analyse financière.
- Import de PDF depuis l'interface.
- Références documentaires (nom du fichier et page).
- Calculs financiers expliqués avec formule et hypothèses.
- Réponse prudente lorsque la base documentaire ne permet pas de conclure.

## Installation locale
```bash
python -m venv .venv
# Windows : .venv\Scripts\activate
# macOS/Linux : source .venv/bin/activate
pip install -r requirements.txt
```
Copier `.env.example` vers `.env`, puis ajouter une clé API OpenRouter dans `OPENROUTER_API_KEY`.

## Lancement
```bash
streamlit run app.py
```
Dans l'application : importer les PDF, cliquer sur « Construire / actualiser l'index », puis poser une question.

## Organisation documentaire recommandée
- `documents/fiscal/` : Code général des impôts, lois de finances, notes circulaires DGI, guides officiels.
- `documents/comptabilite/` : CGNC, PCGE, loi 9-88, normes et supports autorisés.
- `documents/finance/` : cours de finance, gestion financière, analyse des états financiers, budgets et tableaux de bord.

Utiliser des documents officiels et à jour. Le dépôt ne contient pas les textes officiels : ils doivent être ajoutés par l'utilisateur selon les droits et conditions de réutilisation applicables.

## Architecture
1. Constitution du corpus documentaire.
2. Extraction du texte PDF avec PyMuPDF et conservation des pages.
3. Nettoyage et découpage en segments de 1 000 caractères avec chevauchement de 150 caractères.
4. Embeddings multilingues avec Sentence Transformers.
5. Index vectoriel FAISS.
6. Recherche lexicale BM25 et fusion RRF.
7. Reclassement des passages avec Cross-Encoder.
8. Génération de réponses par LLM via OpenRouter et interface Streamlit.
9. Tests manuels et validation de la traçabilité des sources.

## Limites et précautions
- La fiabilité dépend de la qualité, de l'exhaustivité et de l'actualité des PDF importés.
- L'index doit être reconstruit après toute modification du corpus.
- L'agent ne garantit pas la conformité d'une déclaration ou d'une décision réelle.
- Vérifier les références et la version des textes avant toute utilisation professionnelle.
- Ne jamais publier `.env`, une clé API ou des données confidentielles.

## Tests à réaliser avant présentation
Tester au minimum : une question sur l'IS, une sur la TVA, une écriture comptable, une question sur les amortissements, un calcul de ratio financier, une analyse de trésorerie et une question absente du corpus. Vérifier que les sources affichées correspondent bien aux extraits utilisés.
