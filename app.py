import os
import sys

import dotenv
import streamlit as st

# Ensure the src/ package directory is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

# Ensure DB schema is up to date (migrate existing DB, create schema if not present)
from prompt_template.database import init_db

init_db()

dotenv.load_dotenv()

# Ensure required directories exist
os.makedirs("uploads", exist_ok=True)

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

# ── Global responsive CSS ──────────────────────────────────────────────────
st.markdown(
    """
<style>
/* Responsive column stacking on narrow screens */
@media (max-width: 640px) {
    /* Larger touch targets for action buttons */
    button[kind="secondary"],
    button[kind="primary"] {
        min-height: 2.5rem !important;
        min-width: 2.5rem !important;
        font-size: 1rem !important;
    }
    /* Better spacing in form fields */
    .stTextInput, .stTextArea, .stSelectbox, .stSlider {
        margin-bottom: 0.75rem !important;
    }
    /* Reduce heading sizes */
    h1 {
        font-size: 1.5rem !important;
    }
    h3 {
        font-size: 1.1rem !important;
    }
    /* Make table-like layouts scrollable horizontally instead of wrapping */
    div[data-testid="column"]:has(> strong) + div[data-testid="column"] + div[data-testid="column"] + div[data-testid="column"] {
        overflow-x: auto;
    }
    .stMarkdown {
        overflow-x: auto;
        white-space: nowrap;
    }
    /* Reduce font in table rows */
    .stVerticalBlock .stVerticalBlock p, .stVerticalBlock .stVerticalBlock strong {
        font-size: 0.85rem !important;
    }
    /* Pagination buttons full width */
    button[key="prev_page"],
    button[key="next_page"] {
        width: 100% !important;
    }
    /* History page - make entries more compact */
    .stVerticalBlockBorderWrapper {
        margin-bottom: 0.5rem !important;
    }
}
/* Tablet adjustments */
@media (min-width: 641px) and (max-width: 1024px) {
    /* Auto-collapse sidebar, show only hamburger */
    section[data-testid="stSidebar"]:not([aria-expanded="true"]) {
        width: 0 !important;
        min-width: 0 !important;
    }
    /* Compact headings */
    h1 {
        font-size: 1.6rem !important;
    }
    h3 {
        font-size: 1.1rem !important;
    }
    /* Reduce font in table rows */
    .stVerticalBlock .stVerticalBlock p, .stVerticalBlock .stVerticalBlock strong {
        font-size: 0.85rem !important;
    }
    /* Tighter spacing in form fields */
    .stTextInput, .stTextArea, .stSelectbox, .stSlider {
        margin-bottom: 0.5rem !important;
    }
    /* Model dropdown labels truncate with ellipsis */
    [data-testid="stSelectbox"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSelectbox"] .st-emotion-cache-1g3n6z3 p {
        white-space: nowrap !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
        max-width: 280px !important;
    }
    /* Code blocks don't overflow */
    code, pre {
        white-space: pre-wrap !important;
        word-break: break-word !important;
    }
    /* Pagination buttons more compact */
    button[key="prev_page"],
    button[key="next_page"] {
        font-size: 0.85rem !important;
        padding: 0.25rem 0.5rem !important;
    }
}
</style>
""",
    unsafe_allow_html=True,
)

home = st.Page("pages/00_home.py", title="Home", icon="🏠")
create = st.Page("pages/01_create.py", title="Create Template", icon="➕")
run = st.Page("pages/02_run.py", title="Run Template", icon="🚀")
history = st.Page("pages/03_history.py", title="History", icon="📜")

pg = st.navigation([home, create, run, history])
pg.run()
