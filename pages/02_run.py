"""Run Template page — select a template, fill in fields, call Gemini, see results."""

import json
import os
import re

import streamlit as st

from prompt_template.llm_client import generate, get_output_type
from prompt_template.history_store import save_execution
from prompt_template.template_store import get_template, list_templates
from prompt_template.flow_engine import get_flow_input_groups, execute_flow, replace_variables

st.set_page_config(page_title="Run Template", layout="wide")
st.title("▶️ Run Prompt Template")

# ── Template Selector ──────────────────────────────────────────────────────

templates = list_templates()
if not templates:
    st.info("No templates yet. Create a template first!")
    if st.button("+ Create Template"):
        st.switch_page("pages/01_create.py")
    st.stop()

template_options = {t["name"]: t["id"] for t in templates}

# Pre-select template if coming from Home page ▶️ button.
# Store the index in session state so it persists across reruns
# (avoiding Streamlet resetting the selectbox when index changes).
if "_run_tid" in st.session_state:
    run_tid = st.session_state.pop("_run_tid")
    for i, (name, tid) in enumerate(template_options.items()):
        if tid == run_tid:
            st.session_state._run_default_index = i
            break

default_index = st.session_state.get("_run_default_index", 0)

selected_name = st.selectbox(
    "Select Template",
    options=list(template_options.keys()),
    index=default_index,
)

if not selected_name:
    st.stop()

template_id = template_options[selected_name]
template = get_template(template_id)

if not template:
    st.error("Template not found.")
    st.stop()

is_flow = template.get("is_flow", 0)

system_prompt = template.get("system_prompt", "")
prompt_preview = system_prompt[:200]
if len(system_prompt) > 200:
    prompt_preview += "…"
st.markdown(f"**System Prompt:** `{prompt_preview}`")

# ── Field Renderer Helper ──────────────────────────────────────────────────


def _render_field(field, skey, group_values, group_files):
    label = field["label"]
    required = bool(field.get("required", 0))
    placeholder = field.get("placeholder", "")
    ftype = field["type"]

    if ftype == "TEXT":
        val = st.text_input(label, key=skey, placeholder=placeholder, help="Required" if required else "")
        group_values[field["key"]] = val

    elif ftype == "TEXTAREA":
        val = st.text_area(label, key=skey, placeholder=placeholder, help="Required" if required else "")
        group_values[field["key"]] = val

    elif ftype == "IMAGE":
        uploaded = st.file_uploader(label, key=skey, type=["png", "jpg", "jpeg", "gif", "webp"],
                                    help="Required" if required else "")
        if uploaded:
            file_path = os.path.join("uploads", uploaded.name)
            with open(file_path, "wb") as f:
                f.write(uploaded.getbuffer())
            group_files.append(file_path)
            group_values[field["key"]] = f"[Image: {uploaded.name}]"

    elif ftype == "FILE":
        uploaded = st.file_uploader(label, key=skey, help="Required" if required else "")
        if uploaded:
            file_path = os.path.join("uploads", uploaded.name)
            with open(file_path, "wb") as f:
                f.write(uploaded.getbuffer())
            group_files.append(file_path)
            group_values[field["key"]] = f"[File: {uploaded.name}]"

    elif ftype == "NUMBER":
        val = st.number_input(label, key=skey, help="Required" if required else "")
        group_values[field["key"]] = str(val)

    elif ftype == "BOOLEAN":
        val = st.checkbox(label, key=skey)
        group_values[field["key"]] = str(val)

    elif ftype == "SELECT":
        options_raw = field.get("select_options", "")
        options = [ln.strip() for ln in options_raw.split("\n") if ln.strip()] if options_raw else []
        if options:
            val = st.selectbox(label, options, key=skey)
        else:
            val = st.selectbox(label, ["(no options)"], key=skey)
        group_values[field["key"]] = val

    return skey


# ── Dynamic Form Rendering ─────────────────────────────────────────────────

st.subheader("Input Values")

if is_flow:
    input_groups = get_flow_input_groups(template["id"])
    if not input_groups:
        st.info("This flow template has no sub-template bindings yet.")

    user_values_by_group = {}

    for group in input_groups:
        path_str = "__".join(group["path"])
        st.markdown(f"**{group['path_display']}** - *{group['template_name']}*")
        with st.container(border=True):
            group_values = {}
            group_files = []
            for field in group["inputs"]:
                skey = f"inp_{path_str}_{field['id']}"
                _render_field(field, skey, group_values, group_files)
            group_values["_files"] = group_files
            user_values_by_group[path_str] = group_values

    if template.get("inputs"):
        st.markdown("**Main Template Inputs**")
        with st.container(border=True):
            main_values = {}
            main_files = []
            for field in template["inputs"]:
                skey = f"inp_main_{field['id']}"
                _render_field(field, skey, main_values, main_files)
            main_values["_files"] = main_files
            user_values_by_group["_main"] = main_values

    st.session_state._flow_user_values = user_values_by_group

else:
    user_values = {}
    uploaded_files = []

    for field in template.get("inputs", []):
        skey = f"field_{field['id']}"
        _render_field(field, skey, user_values, uploaded_files)

    st.session_state._user_values = user_values
    st.session_state._uploaded_files = uploaded_files

# ── Video Model Settings ──────────────────────────────────────────────────
if template["model"].startswith(("veo", "wan")):
    st.subheader("🎬 Video Settings")
    video_size = st.text_input(
        "Size (width*height)",
        value="1280*720",
        key="_video_size",
        help="Output video resolution. Only used for DashScope/Wan models.",
    )
    video_duration = st.number_input(
        "Duration (seconds)",
        min_value=1,
        max_value=60,
        value=5,
        key="_video_duration",
        help="Video duration in seconds.",
    )
else:
    video_size = "1280*720"
    video_duration = 5

# ── TTS Model Settings ──────────────────────────────────────────────────────
output_type = get_output_type(template["model"])
voice = "Puck"  # default for Gemini TTS
language = "Auto"
if output_type == "audio":
    st.subheader("🔊 TTS Settings")
    if template["model"].startswith("qwen"):
        voice_options = ["Cherry", "Serena", "Ethan", "Stella", "Moon", "Kai"]
        default_voice = "Cherry"
    elif "tts" in template["model"]:
        voice_options = ["alloy", "ash", "ballad", "coral", "echo", "fable", "onyx", "nova", "sage", "shimmer", "verse", "marin", "cedar"]
        default_voice = "alloy"
    else:
        voice_options = ["Puck", "Charon", "Kore", "Fenrir", "Aoede"]
        default_voice = "Puck"
    voice = st.selectbox(
        "Voice",
        options=voice_options,
        index=voice_options.index(default_voice),
        key="_tts_voice",
    )
    language = st.selectbox(
        "Language",
        options=["Auto", "vi-VN", "en-US", "zh-CN", "ja-JP", "ko-KR"],
        key="_tts_language",
    )

# ── Run Button ──────────────────────────────────────────────────────────────

if st.button("🚀 Run", type="primary"):
    if is_flow:
        user_values_by_group = st.session_state.get("_flow_user_values", {})
        errors = []

        for group in input_groups:
            path_str = "__".join(group["path"])
            group_data = user_values_by_group.get(path_str, {})
            for field in group["inputs"]:
                if field.get("required") and not str(group_data.get(field["key"], "")).strip():
                    errors.append(f"'{field['label']}' ({group['path_display']}) is required.")

        if template.get("inputs"):
            main_data = user_values_by_group.get("_main", {})
            for field in template["inputs"]:
                if field.get("required") and not str(main_data.get(field["key"], "")).strip():
                    errors.append(f"'{field['label']}' (main template) is required.")

        if errors:
            for err in errors:
                st.error(err)
        else:
            with st.spinner("Executing flow..."):
                try:
                    result = execute_flow(template, user_values_by_group)

                    st.subheader("Response")
                    if result["type"] == "text":
                        st.markdown(result["text"])
                    elif result["type"] == "image":
                        img_src = result.get("response_data") or result["text"]
                        st.image(img_src)
                    elif result["type"] == "video":
                        vid_src = result.get("response_data") or result["text"]
                        st.video(vid_src)
                    elif result["type"] == "audio":
                        aud_src = result.get("response_data") or result["text"]
                        st.audio(aud_src)
                        audio_path = result.get("response_data")
                        if audio_path and os.path.exists(audio_path):
                            with open(audio_path, "rb") as f:
                                st.download_button(
                                    label="Download Audio",
                                    data=f.read(),
                                    file_name=os.path.basename(audio_path),
                                    mime="audio/wav",
                                )
                    else:
                        st.text(result["text"])

                    st.caption(
                        f"Model: {template['model']} | "
                        f"Temperature: {template['temperature']}"
                    )

                    save_execution(
                        template_id=template_id,
                        template_name=template["name"],
                        inputs_dict={
                            "flow_run": True,
                            "user_values_by_group": {
                                k: {kk: vv for kk, vv in v.items() if kk != "_files"}
                                for k, v in user_values_by_group.items()
                            },
                        },
                        response_text=result["text"],
                        response_type=result["type"],
                        response_data=result.get("response_data", ""),
                        model=template["model"],
                        temperature=template["temperature"],
                    )
                    st.success("Execution saved to history.")

                except ValueError as e:
                    st.error(str(e))
                except RuntimeError as e:
                    st.error(f"API Error: {e}")
                except Exception as e:
                    st.error(f"Unexpected error: {e}")

    else:
        errors = []
        for field in template.get("inputs", []):
            if field.get("required") and not st.session_state._user_values.get(field["key"], "").strip():
                errors.append(f"'{field['label']}' is required.")

        if errors:
            for err in errors:
                st.error(err)
        else:
            user_prompt = replace_variables(
                template.get("system_prompt", ""), st.session_state._user_values
            )

            with st.spinner("Calling Gemini API..."):
                try:
                    result = generate(
                        system_prompt=template.get("system_prompt", ""),
                        user_prompt=user_prompt,
                        model=template["model"],
                        temperature=template["temperature"],
                        files=st.session_state._uploaded_files if st.session_state._uploaded_files else None,
                        size=video_size,
                        duration=video_duration,
                        voice_name=voice,
                        voice=voice,
                        language=language,
                    )

                    # ── Display Result ──
                    st.subheader("Response")
                    if result["type"] == "text":
                        st.markdown(result["text"])
                    elif result["type"] == "image":
                        img_src = result.get("response_data") or result["text"]
                        st.image(img_src)
                    elif result["type"] == "video":
                        vid_src = result.get("response_data") or result["text"]
                        st.video(vid_src)
                    elif result["type"] == "audio":
                        aud_src = result.get("response_data") or result["text"]
                        st.audio(aud_src)
                        audio_path = result.get("response_data")
                        if audio_path and os.path.exists(audio_path):
                            with open(audio_path, "rb") as f:
                                audio_bytes = f.read()
                            st.download_button(
                                label="Download Audio",
                                data=audio_bytes,
                                file_name=os.path.basename(audio_path),
                                mime="audio/wav",
                            )
                    else:
                        st.text(result["text"])

                    st.caption(
                        f"Model: {template['model']} | "
                        f"Temperature: {template['temperature']}"
                    )

                    # ── Save to History ──
                    save_execution(
                        template_id=template_id,
                        template_name=template["name"],
                        inputs_dict=st.session_state._user_values,
                        response_text=result["text"],
                        response_type=result["type"],
                        response_data=result.get("response_data", ""),
                        model=template["model"],
                        temperature=template["temperature"],
                    )
                    st.success("Execution saved to history.")

                except ValueError as e:
                    st.error(str(e))
                except RuntimeError as e:
                    st.error(f"API Error: {e}")
                except Exception as e:
                    st.error(f"Unexpected error: {e}")
