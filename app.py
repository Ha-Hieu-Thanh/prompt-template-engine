import streamlit as st

home = st.Page("pages/00_home.py", title="Home", icon="🏠")
create = st.Page("pages/01_create.py", title="Create Template", icon="✚")
run = st.Page("pages/02_run.py", title="Run Template", icon="▶")
history = st.Page("pages/03_history.py", title="History", icon="📜")

pg = st.navigation([home, create, run, history])
pg.run()
