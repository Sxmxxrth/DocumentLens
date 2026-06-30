import os

import chromadb
import streamlit as st
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from mistralai import Mistral
from pypdf import PdfReader

PDF_PATH = os.getenv("PDF_PATH", "Document.pdf")
CHROMA_DIR = os.getenv("CHROMA_DIR", "./chroma_db")
COLLECTION_NAME = "doc_chunks"

load_dotenv()

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
mistral_client = Mistral(api_key=MISTRAL_API_KEY) if MISTRAL_API_KEY else None


def read_pdf(path: str) -> str:
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


@st.cache_resource
def get_collection():
    if not os.path.exists(PDF_PATH):
        raise FileNotFoundError(
            f"PDF file not found at {PDF_PATH}. Place your document there or set PDF_PATH in your environment."
        )

    embed_fn = SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    client = chromadb.PersistentClient(path=CHROMA_DIR)

    existing = [collection.name for collection in client.list_collections()]
    if COLLECTION_NAME in existing:
        st.write("Loading existing ChromaDB collection...")
        return client.get_collection(name=COLLECTION_NAME, embedding_function=embed_fn)

    st.write("Building ChromaDB from PDF for the first time...")
    raw_text = read_pdf(PDF_PATH)

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_text(raw_text)

    collection = client.create_collection(name=COLLECTION_NAME, embedding_function=embed_fn)
    collection.add(
        documents=chunks,
        ids=[f"chunk_{i}" for i in range(len(chunks))],
    )

    st.write(f"Stored {len(chunks)} chunks in ChromaDB.")
    return collection


def answer_question(question: str, collection):
    results = collection.query(query_texts=[question], n_results=3)
    docs = results["documents"][0]

    if not docs:
        return "I could not find this information in the document.", []

    context = "\n\n---\n\n".join(docs)
    prompt = f"""You are a document assistant. Answer ONLY using the context below.
If the answer is not in the context, say exactly:
\"I could not find this information in the document.\"

Do NOT use any outside knowledge. Do NOT guess.

CONTEXT:
{context}

QUESTION: {question}

ANSWER:"""

    if mistral_client is None:
        return "MISTRAL_API_KEY is not set. Please add it to your environment before asking questions.", docs

    response = mistral_client.chat.complete(
        model="mistral-small-latest",
        messages=[{"role": "user", "content": prompt}],
    )
    answer = response.choices[0].message.content.strip()
    return answer, docs


st.set_page_config(page_title="Document QA Bot", page_icon="📄")
st.title("📄 Document QA Chatbot")
st.caption("Answers come only from the loaded document. Outside knowledge is blocked.")
st.info(f"📂 Source document: **{PDF_PATH}**")

try:
    collection = get_collection()
except Exception as exc:
    st.error(str(exc))
    st.stop()

st.divider()

if "history" not in st.session_state:
    st.session_state.history = []

for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

user_input = st.chat_input("Ask something about the document...")

if user_input:
    st.session_state.history.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    with st.spinner("Searching document and generating answer..."):
        answer, sources = answer_question(user_input, collection)

    st.session_state.history.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.write(answer)

    if sources:
        with st.expander("🔍 Show retrieved document chunks"):
            for i, chunk in enumerate(sources, 1):
                st.markdown(f"**Chunk {i}:**")
                st.write(chunk)
                st.divider()
