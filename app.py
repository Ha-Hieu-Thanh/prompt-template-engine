import os
import sys

import dotenv
import streamlit as st

# Ensure the src/ package directory is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

dotenv.load_dotenv()

APP_PASSWORD = os.getenv("APP_PASSWORD")

if APP_PASSWORD:
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if not st.session_state.authenticated:
        st.set_page_config(page_title="Login")
        st.markdown(
            "<style>"
            "[data-testid='stSidebar']{display:none}"
            "[data-testid='collapsedControl']{display:none}"
            "header{display:none}"
            "</style>",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<h1 style='text-align: center;'>🔐 App Login</h1>",
            unsafe_allow_html=True,
        )
        _, col, _ = st.columns([1, 2, 1])
        with col:
            with st.form("login"):
                password = st.text_input(
                    "Password", type="password", placeholder="Enter app password..."
                )
                if st.form_submit_button("Login", type="primary", use_container_width=True):
                    if password == APP_PASSWORD:
                        st.session_state.authenticated = True
                        st.rerun()
                    else:
                        st.error("Incorrect password.")
        st.stop()

home = st.Page("pages/00_home.py", title="Home", icon="🏠")
create = st.Page("pages/01_create.py", title="Create Template", icon="➕")
run = st.Page("pages/02_run.py", title="Run Template", icon="🚀")
history = st.Page("pages/03_history.py", title="History", icon="📜")

pg = st.navigation([home, create, run, history])
pg.run()
