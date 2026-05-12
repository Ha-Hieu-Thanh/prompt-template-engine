import streamlit as st
from template_store import list_templates, delete_template

st.set_page_config(page_title="Prompt Templates", layout="wide")

st.title("📋 Prompt Templates")
st.markdown("Create and run reusable AI prompt templates with Gemini.")

templates = list_templates()

if not templates:
    st.info("No templates yet. Create your first template!")
    if st.button("+ Create New Template", type="primary"):
        st.session_state.pop("_edit_tid", None)
        st.switch_page("pages/01_create.py")
    st.stop()

for t in templates:
    col1, col2, col3, col4 = st.columns([3, 2, 1, 2])

    with col1:
        st.write(f"**{t['name']}**")
        desc = t.get("description", "") or ""
        st.caption(desc[:100] + ("..." if len(desc) > 100 else ""))

    with col2:
        st.write(f"Model: {t['model']}")

    with col3:
        st.write(f"ID: {t['id']}")

    with col4:
        if st.button("▶️ Run", key=f"run_{t['id']}"):
            st.switch_page("pages/02_run.py")
        if st.button("✏️ Edit", key=f"edit_{t['id']}"):
            st.session_state._edit_tid = t['id']
            st.switch_page("pages/01_create.py")

    with st.popover("🗑️ Delete", key=f"del_{t['id']}"):
        st.warning(f"Delete template '{t['name']}'? This also removes execution history.")
        if st.button("Confirm Delete", key=f"confirm_{t['id']}"):
            delete_template(t["id"])
            st.rerun()

    st.divider()
