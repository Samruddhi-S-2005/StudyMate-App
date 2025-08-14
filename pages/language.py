import streamlit as st

# --- Authentication Check ---
# PASTE THE CODE BLOCK HERE
if not st.session_state.get("logged_in", False):
    st.error("Please log in first to access this page.")
    st.stop()
# --- END OF CODE BLOCK ---


st.title("🌐 Language Settings")
st.write("Select your preferred language for the application content.")

languages = ["English", "Hindi", "Tamil", "Telugu", "Kannada"]
selected_lang = st.selectbox("Choose a language", languages)

st.write(f"Content will be displayed in {selected_lang}.")