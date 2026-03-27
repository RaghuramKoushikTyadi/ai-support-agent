import streamlit as st
import sqlite3
import os
from dotenv import load_dotenv

load_dotenv()

# --- Database Init ---

def init_db():
    conn = sqlite3.connect("support.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chats(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_query TEXT,
            agent_response TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_query TEXT,
            reason TEXT,
            status TEXT,
            user_id INTEGER,
            created_at TEXT, 
            resolved_at TEXT 
        )
    """)
    conn.commit()
    conn.close()

init_db()

# --- Session State Init ---
if "user_logged_in" not in st.session_state:
    st.session_state.user_logged_in = False
if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False
if "page" not in st.session_state:
    st.session_state.page = "login" # Default to user login view

# --- AUTO REDIRECT ---
if st.session_state.user_logged_in:
    st.switch_page("pages/user.py")
if st.session_state.admin_logged_in:
    st.switch_page("pages/admin.py")

# --- UI Header ---
st.title("🎫 Support Portal")

# Navigation Tabs
col1, col2, col3 = st.columns(3)
if col1.button("User Login", use_container_width=True):
    st.session_state.page = "login"
if col2.button("Register", use_container_width=True):
    st.session_state.page = "register"
if col3.button("Admin", use_container_width=True):
    st.session_state.page = "admin"

st.divider()

# --- Login / Register Logic ---
if st.session_state.page == "login":
    st.subheader("User Login")
    with st.form("user_login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")

        if submitted:
            conn = sqlite3.connect("support.db")
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM users WHERE username=? AND password=?", (username, password))
            user = cursor.fetchone()
            conn.close()

            if user:
                st.session_state.user_logged_in = True
                st.session_state.user_id = user[0]
                st.success("Logged in!")
                st.rerun() # Triggers the auto-redirect above
            else:
                st.error("Invalid credentials")

elif st.session_state.page == "register":
    st.subheader("Register")
    with st.form("register_form"):
        username = st.text_input("Choose Username")
        password = st.text_input("Choose Password", type="password")
        submitted = st.form_submit_button("Create Account")

        if submitted:
            conn = sqlite3.connect("support.db")
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
                conn.commit()
                st.success("Account created! You can now log in.")
            except sqlite3.IntegrityError:
                st.error("Username already exists. Choose a different one.")
            finally:
                conn.close()

elif st.session_state.page == "admin":
    st.subheader("Admin Login")
    with st.form("admin_login_form"):
        username = st.text_input("Admin Username")
        password = st.text_input("Admin Password", type="password")
        submitted = st.form_submit_button("Login as Admin")

        if submitted:
            if username == os.getenv("ADMIN_USERNAME") and password == os.getenv("ADMIN_PASSWORD"):
                st.session_state.admin_logged_in = True
                st.success("Admin logged in!")
                st.rerun()
            else:
                st.error("Invalid admin credentials")