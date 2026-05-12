import streamlit as st
from template_store import list_templates, delete_template

st.set_page_config(page_title="Prompt Templates", layout="wide")

# Tighten row heights to fit content
st.markdown("""
<style>
.element-container { margin: 0 !important; padding: 0 !important; }
p { margin-bottom: 0 !important; }
.stCaption { padding-top: 0 !important; }
[data-testid="column"] > div { line-height: 1.3 !important; }
</style>
""", unsafe_allow_html=True)

tcol, bcol = st.columns([3, 1])
with tcol:
    st.title("📋 Prompt Templates")
with bcol:
    st.write("")
    st.write("")
    if st.button("Create", type="primary"):
        st.session_state.pop("_edit_tid", None)
        st.switch_page("pages/01_create.py")

st.markdown("Create and run reusable AI prompt templates with Gemini.")

templates = list_templates()

if not templates:
    st.info("No templates yet. Create your first template!")
    st.stop()

# Pagination
PAGE_SIZE = 5
total_pages = max(1, (len(templates) + PAGE_SIZE - 1) // PAGE_SIZE)

if "page" not in st.session_state or st.session_state.page >= total_pages:
    st.session_state.page = 0

page = st.session_state.page
start = page * PAGE_SIZE
end = start + PAGE_SIZE
page_templates = templates[start:end]

# Table header
hdr = st.columns([3, 4, 2, 3])
hdr[0].markdown("**Name**")
hdr[1].markdown("**Description**")
hdr[2].markdown("**Model**")
hdr[3].markdown("**Actions**")

st.divider()

# Table rows
for t in page_templates:
    col1, col2, col3, col4 = st.columns([3, 4, 2, 3])

    with col1:
        st.write(f"**{t['name']}**")

    with col2:
        desc = t.get("description", "") or ""
        st.caption(desc[:100] + ("..." if len(desc) > 100 else ""))

    with col3:
        st.write(t['model'])

    with col4:
        acol1, acol2, acol3, _ = st.columns([1, 1, 1, 2], gap="small")
        with acol1:
            if st.button("▶️", key=f"run_{t['id']}"):
                st.switch_page("pages/02_run.py")
        with acol2:
            if st.button("✏️", key=f"edit_{t['id']}"):
                st.session_state._edit_tid = t['id']
                st.switch_page("pages/01_create.py")
        with acol3:
            with st.popover("🗑️", key=f"del_{t['id']}"):
                st.warning(f"Delete template '{t['name']}'? This also removes execution history.")
                if st.button("Confirm Delete", key=f"confirm_{t['id']}"):
                    delete_template(t["id"])
                    st.rerun()

    st.divider()

# Pagination controls
prev_col, page_col, next_col, _ = st.columns([1, 2, 1, 2])

with prev_col:
    if st.button("◀ Previous", disabled=(page == 0), key="prev_page"):
        st.session_state.page -= 1
        st.rerun()

with page_col:
    st.markdown(f"**Page {page + 1} of {total_pages}**")

with next_col:
    if st.button("Next ▶", disabled=(page >= total_pages - 1), key="next_page"):
        st.session_state.page += 1
        st.rerun()
