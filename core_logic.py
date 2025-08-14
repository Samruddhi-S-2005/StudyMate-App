# core_logic.py
import streamlit as st
import os
from dotenv import load_dotenv

# --- LangChain Imports ---
from langchain_community.vectorstores import FAISS
# We need BOTH the chat wrapper AND the endpoint connection
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains.history_aware_retriever import create_history_aware_retriever
from langchain_core.messages import HumanMessage, SystemMessage

# --- Document Processing ---
import fitz  # PyMuPDF

# --- Caching ---
@st.cache_resource
def get_embedding_model():
    """Loads the embedding model. Runs once per session."""
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

@st.cache_data
def process_pdfs(_files):
    """Processes uploaded PDFs into a searchable vector store."""
    all_text = ""
    for file in _files:
        doc = fitz.open(stream=file.getvalue(), filetype="pdf")
        for page in doc:
            all_text += page.get_text()
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    docs = text_splitter.create_documents([all_text])
    
    embedding_model = get_embedding_model()
    vector_store = FAISS.from_documents(documents=docs, embedding=embedding_model)
    return vector_store

# --- Language Model ---
@st.cache_resource
def get_llm():
    """Initializes the LLM and wraps it in a Chat interface. Runs once."""
    load_dotenv()
    if not os.getenv("HUGGINGFACEHUB_API_TOKEN"):
        st.error("Hugging Face API token not found. Please set it in your .env file.")
        return None
    
    # 1. Create the basic "engine" that connects to the Hugging Face endpoint
    llm_endpoint = HuggingFaceEndpoint(
        repo_id="google/gemma-2-9b-it",
        task="text-generation",
        max_new_tokens=512,
        huggingfacehub_api_token=os.getenv("HUGGINGFACEHUB_API_TOKEN"),
    )
    
    # 2. Use the "adapter" to make the engine behave like a chat model
    chat_model = ChatHuggingFace(llm=llm_endpoint)
    
    return chat_model

# --- Modern LCEL Chains ---
def get_retrieval_chain(vector_store):
    """Creates the main logic chain for RAG."""
    llm = get_llm()
    if llm is None: return None

    retriever = vector_store.as_retriever()

    # This prompt helps the AI rephrase a follow-up question
    contextualize_q_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "Given a chat history and the latest user question, formulate a standalone question that can be understood without the chat history. Do NOT answer the question, just reformulate it."),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )
    history_aware_retriever = create_history_aware_retriever(
        llm, retriever, contextualize_q_prompt
    )

    # This is the main prompt for answering the question
    qa_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "You are an assistant for question-answering. Use the retrieved context to answer the question concisely.\n\n{context}"),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )

    Youtube_chain = create_stuff_documents_chain(llm, qa_prompt)
    rag_chain = create_retrieval_chain(history_aware_retriever, Youtube_chain)
    return rag_chain

# --- Feature Generation ---
def generate_feature(feature_type, chunks):
    """Generates cheatsheets or flashcards."""
    llm = get_llm()
    if llm is None or not chunks: return "Could not generate."

    context_text = "\n".join(chunk.page_content for chunk in chunks[:5])
    
    if feature_type == 'cheatsheet':
        system_prompt = "You are an assistant that creates concise cheatsheets from text. Include a summary and key bullet points."
        human_prompt = f"Create a cheatsheet for this text:\n\n{context_text}"
    elif feature_type == 'flashcards':
        system_prompt = "You are an assistant that creates 5 flashcards from text. Format each card strictly as: 'Term: [Term]\nDefinition: [Definition]'"
        human_prompt = f"Create 5 flashcards for this text:\n\n{context_text}"
    else:
        return "Unknown feature type."

    messages = [SystemMessage(content=system_prompt), HumanMessage(content=human_prompt)]
    response = llm.invoke(messages)
    return response.content