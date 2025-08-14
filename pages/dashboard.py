# pages/dashboard.py
import streamlit as st
from core_logic import process_pdfs, get_retrieval_chain, generate_feature
# THIS IS THE NEW LINE YOU ARE ADDING
from langchain_core.messages import HumanMessage, AIMessage

# --- Auth Check ---
if not st.session_state.get("logged_in", False):
    st.error("Please log in first.")
    st.stop()

# --- Page Setup ---
st.title("📚 StudyMate Dashboard")

# --- PDF Upload and Processing ---
uploaded_files = st.file_uploader("Upload your PDFs", type="pdf", accept_multiple_files=True)

if uploaded_files:
    # Use a unique key for the vector store based on file names to avoid reprocessing
    file_names = "".join(f.name for f in uploaded_files)
    if "vector_store_key" not in st.session_state or st.session_state.vector_store_key != file_names:
        with st.spinner("Analyzing documents... This may take a moment."):
            st.session_state.vector_store = process_pdfs(uploaded_files)
            st.session_state.vector_store_key = file_names
            # Clear old chat history when new docs are uploaded
            if "chat_history" in st.session_state:
                del st.session_state.chat_history
        st.success("Documents ready!")

st.write("---")

# --- Main App Interface ---
if "vector_store" in st.session_state:
    # Initialize chat history
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Get the retrieval chain
    rag_chain = get_retrieval_chain(st.session_state.vector_store)

    # --- Chat Interface ---
    st.header("Chat with your Documents")
    for message in st.session_state.chat_history:
        with st.chat_message(message.type):
            st.markdown(message.content)

    if prompt := st.chat_input("Ask a question about your PDFs"):
        st.chat_message("human").markdown(prompt)
        
        if rag_chain is not None:
            with st.spinner("Thinking..."):
                response = rag_chain.invoke({"input": prompt, "chat_history": st.session_state.chat_history})
                st.chat_message("ai").markdown(response["answer"])
                # Add both human and AI messages to history for context
                st.session_state.chat_history.append(HumanMessage(content=prompt))
                # THIS LINE IS ALSO IMPROVED FOR BETTER CHAT HISTORY
                st.session_state.chat_history.append(AIMessage(content=response["answer"]))
        else:
            st.error("Could not initialize AI chain. Please check API key.")

    # --- Feature Buttons ---
    st.write("---")
    st.header("Additional Tools")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Generate Cheatsheet"):
            with st.spinner("Creating cheatsheet..."):
                chunks = st.session_state.vector_store.docstore._dict.values()
                cheatsheet = generate_feature('cheatsheet', list(chunks))
                st.session_state.cheatsheet = cheatsheet

    with col2:
        if st.button("Generate Flashcards"):
            with st.spinner("Creating flashcards..."):
                chunks = st.session_state.vector_store.docstore._dict.values()
                flashcards_text = generate_feature('flashcards', list(chunks))
                
                flashcards = []
                try:
                    lines = flashcards_text.strip().split("\n")
                    for i in range(0, len(lines), 2):
                        if "Term:" in lines[i] and "Definition:" in lines[i+1]:
                            term = lines[i].replace("Term:", "").strip()
                            definition = lines[i+1].replace("Definition:", "").strip()
                            flashcards.append({"front": term, "back": definition})
                except Exception:
                    flashcards.append({"front": "Error", "back": "Could not parse AI response."})
                st.session_state.flashcards = flashcards

    # --- Display Features ---
    if "cheatsheet" in st.session_state:
        st.subheader("Generated Cheatsheet")
        st.markdown(st.session_state.cheatsheet)
        st.download_button("Download Cheatsheet", st.session_state.cheatsheet, "cheatsheet.md")

    if "flashcards" in st.session_state:
        st.subheader("Generated Flashcards")
        for card in st.session_state.flashcards:
            with st.expander(card["front"]):
                st.write(card["back"])
else:
    st.info("Please upload PDF documents to activate features.")