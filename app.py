import streamlit as st
from pathlib import Path
from rag import build_index, answer_question, index_status
from config import DOCS_DIR

st.set_page_config(page_title="Assistant Finance • Comptabilité • Fiscalité", page_icon="📊", layout="wide")
st.title("📊 Assistant IA – Finance, Comptabilité & Fiscalité")
st.caption("Assistant documentaire spécialisé dans le contexte marocain • Réponses sourcées et calculs explicités")

with st.sidebar:
    st.header("Base documentaire")
    st.write("Ajoutez les textes officiels et documents de cours en PDF. Classez-les si possible dans les dossiers fiscal, comptabilite et finance.")
    uploaded = st.file_uploader("Importer des PDF", type=["pdf"], accept_multiple_files=True)
    if uploaded:
        for f in uploaded:
            target = Path(DOCS_DIR) / f.name
            target.write_bytes(f.getvalue())
        st.success(f"{len(uploaded)} fichier(s) enregistré(s).")
    if st.button("Construire / actualiser l'index", type="primary", use_container_width=True):
        with st.spinner("Extraction, découpage et indexation des documents..."):
            try:
                count = build_index()
                st.success(f"Index construit : {count} passages.")
            except Exception as e:
                st.error(f"Erreur d'indexation : {e}")
    st.divider()
    st.caption(index_status())

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

question = st.chat_input("Ex. Comment comptabiliser une immobilisation ? Quel est le traitement fiscal de cette charge ?")
if question:
    st.session_state.messages.append({"role":"user","content":question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Recherche des sources et préparation de la réponse..."):
            try:
                response = answer_question(question)
            except Exception as e:
                response = f"Une erreur est survenue : {e}\n\nVérifiez la clé API et l'index documentaire."
            st.markdown(response)
    st.session_state.messages.append({"role":"assistant","content":response})

with st.expander("Exemples de questions"):
    st.markdown("""
    - **Fiscalité :** Quelles conditions vérifier avant de déduire une charge ?
    - **Comptabilité :** Propose une écriture comptable pour l'acquisition d'une immobilisation (avec hypothèses).
    - **Finance :** Calcule et interprète le ratio de liquidité générale à partir de ces chiffres : actif circulant 800 000 DH, passif circulant 500 000 DH.
    - **Analyse :** Quels indicateurs suivre dans un tableau de bord de trésorerie ?
    """)
