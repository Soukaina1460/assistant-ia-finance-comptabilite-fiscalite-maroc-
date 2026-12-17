from pathlib import Path
from openai import OpenAI
from config import DOCS_DIR, OPENROUTER_MODEL
from document_loader import extract_pdf_pages
from text_processor import chunk_records
from retrieval import save_index, search, load_index
import os

SYSTEM_PROMPT = """
Tu es un assistant pédagogique spécialisé en finance, comptabilité et fiscalité des entreprises au Maroc.
Règles impératives :
1) Pour les règles juridiques, fiscales et comptables, base-toi prioritairement sur les extraits fournis.
2) N'invente jamais un taux, un article, une date, une référence, une écriture ou une règle.
3) Cite les sources disponibles sous la forme [Document, page X]. Si la source ne donne pas l'article, ne l'invente pas.
4) Si les extraits sont insuffisants ou contradictoires, dis-le clairement et demande le document ou la précision manquante.
5) Distingue explicitement traitement comptable, traitement fiscal et analyse financière.
6) Pour les calculs financiers, affiche formule, données, calcul, résultat et interprétation. Signale les hypothèses.
7) Pour une question fiscale, précise l'année/version du texte lorsque les documents la permettent. Ne présente pas une ancienne version comme actuelle.
8) Réponds en français clair et structuré. Tu peux expliquer les termes techniques simplement.
9) Cet outil est une aide pédagogique et ne remplace pas l'avis d'un expert-comptable, fiscaliste ou conseil juridique.
"""

def build_index():
    pages = extract_pdf_pages(DOCS_DIR)
    chunks = chunk_records(pages)
    if not chunks:
        raise ValueError("Aucun texte PDF exploitable. Ajoutez des PDF non vides dans documents/.")
    return save_index(chunks)

def index_status():
    index, chunks = load_index()
    return f"Index prêt : {len(chunks)} passages." if chunks else "Aucun index. Importez des PDF puis construisez l'index."

def answer_question(question):
    context_chunks = search(question)
    if not context_chunks:
        context = "Aucun extrait documentaire pertinent n'a été trouvé. Ne donne pas de règle fiscale ou comptable comme certaine."
    else:
        context = "\n\n".join(
            f"[{c['filename']}, page {c['page']}, catégorie {c['category']}]\n{c['content']}"
            for c in context_chunks
        )
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY absente des paramètres Secrets de Streamlit.")
    client = OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=api_key,
        default_headers={"HTTP-Referer":"http://localhost:8501","X-Title":"Assistant Finance Comptabilite Fiscalite"}
    )
    completion = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role":"system","content":SYSTEM_PROMPT},
            {"role":"user","content":f"Question : {question}\n\nExtraits documentaires :\n{context}"}
        ],
        temperature=0.1
    )
    answer = completion.choices[0].message.content or "Aucune réponse générée."
    if context_chunks:
        refs = "\n".join(f"- {c['filename']} — page {c['page']}" for c in context_chunks)
        answer += "\n\n**Sources retrouvées**\n" + refs
    return answer
