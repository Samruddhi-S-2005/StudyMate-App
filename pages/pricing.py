# pages/pricing.py
import streamlit as st

# --- Authentication Check ---
if not st.session_state.get("logged_in", False):
    st.error("Please log in first to access this page.")
    st.stop()

st.title("💰 Pricing Plans")
st.header("Free Plan (₹0)")
st.write("- Upload up to 10 PDFs per month (for standard accounts)")
st.write("- Unlimited Chats")
st.write("Register with a valid Student ID for **unlimited** PDF uploads and all features!")

st.header("Premium Plan (₹200/month)")
st.write("- Upload up to 50 PDFs per month")
st.write("- All features included (Cheatsheets, Flashcards, etc.)")
st.button("Upgrade to Premium")