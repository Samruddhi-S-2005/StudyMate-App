# app.py
import streamlit as st
from auth import load_users, save_users

# --- Page Configuration (Do this once at the top) ---
st.set_page_config(
    page_title="StudyMate Login",
    page_icon="📚",
    layout="centered"
)

# --- Load user data and initialize session state ---
if "registered_users" not in st.session_state:
    st.session_state.registered_users = load_users()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_info" not in st.session_state:
    st.session_state.user_info = {}

# --- Main Page UI and Logic ---

def show_login_page():
    st.title("📚 StudyMate")
    st.info("Your AI-Powered Learning Assistant")

    tab1, tab2 = st.tabs(["**Login**", "**Register**"])

    # --- LOGIN LOGIC ---
    with tab1:
        with st.form("login_form"):
            st.subheader("Login to your account")
            username_login = st.text_input("Email / Student ID", key="username_login")
            password_login = st.text_input("Password", type="password", key="password_login")
            login_button = st.form_submit_button("Login", use_container_width=True)

            if login_button:
                users = st.session_state.registered_users
                # Check if user exists and password is correct
                if username_login in users and users[username_login]["password"] == password_login:
                    st.session_state.logged_in = True
                    st.session_state.user_info = {"id": username_login, **users[username_login]}
                    st.rerun() 
                else:
                    st.error("Invalid email/ID or password.")

    # --- REGISTRATION LOGIC ---
    with tab2:
        with st.form("register_form"):
            st.subheader("Create a new account")
            reg_username = st.text_input("Email / Student ID", key="reg_username")
            reg_password = st.text_input("Create Password", type="password", key="reg_password")
            reg_button = st.form_submit_button("Register", use_container_width=True)

            if reg_button:
                users = st.session_state.registered_users
                is_student = ".edu" in reg_username or "@student" in reg_username 
                
                if not reg_username or not reg_password:
                    st.error("Please enter a valid email/ID and password.")
                elif reg_username in users:
                    st.error("This email or student ID is already registered.")
                else:
                    # Add new user to the dictionary
                    users[reg_username] = {"password": reg_password, "is_student": is_student}
                    # Save updated dictionary to the file
                    save_users(users)
                    # Update the session state with the fresh data
                    st.session_state.registered_users = users
                    st.success("Account created! Please go to the Login tab to sign in.")

def show_main_app():
    # If logged in, Streamlit's multipage feature shows the sidebar navigation
    st.sidebar.success(f"Logged in as: {st.session_state.user_info['id']}")
    
    st.title("Welcome to StudyMate! 👋")
    st.write("Select a page from the sidebar on the left to get started.")
    st.image("https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?q=80&w=2070", caption="Happy Studying!")

# --- App Router ---
if not st.session_state.logged_in:
    show_login_page()
else:
    show_main_app()