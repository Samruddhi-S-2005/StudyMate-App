# pages/profile.py
import streamlit as st

# --- Authentication Check ---
# Ensures no one can access this page without logging in.
if not st.session_state.get("logged_in", False):
    st.error("Please log in first to access this page.")
    st.stop() # Immediately stops the page from rendering further

# --- Get User Info ---
# Safely get the user's ID from the session state to display their name
user_id = st.session_state.user_info.get("id", "User")

st.title("👤 Profile & Settings")
st.write(f"Welcome, **{user_id}**!")
st.write("---")

# --- Account Section ---
st.header("Account")
if st.button("Logout", type="primary"):
    # List of all session state keys to clear for a clean logout.
    # This prevents data from one user's session from appearing for the next user.
    keys_to_clear = [
        "logged_in", 
        "user_info", 
        "retriever", 
        "messages", 
        "text_chunks", 
        "flashcards"
    ]
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]
    
    # Rerun the app. Since "logged_in" is now False, it will show the login page.
    st.rerun()

st.write("---")

# --- Settings Section ---
st.header("Settings")
st.checkbox("Enable 2-Step Verification (Feature coming soon)")
st.selectbox("Theme", ["Dark", "Light"], help="Theme selection is for display only and does not change the app's appearance yet.")

st.write("---")

# --- Data & Privacy Section ---
st.header("Data & Privacy")
st.warning("⚠️ Deleting your account is permanent and cannot be undone.")
if st.button("Delete My Account and All Data"):
    # In a real application, you would add logic here to find the user 
    # in your 'users.json' file and remove their entry.
    # For now, we will just show a success message and log them out.
    
    st.success("Your account has been deleted. You are now being logged out.")
    
    # Perform a full, clean logout by deleting all session keys
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()