from __future__ import annotations

import os
from pathlib import Path
from datetime import date

import streamlit as st
import plotly.graph_objects as go

from core.ai_client import ask_tutor, local_response, MODEL
from core.file_processor import process_upload, MAX_FILE_MB, MAX_FILES_PER_MESSAGE
from core.graph_engine import graph_from_spec
from core.prompts import BOARDS, BOARD_SUBJECTS, LANGUAGES, ANSWER_STYLES, SAT_SECTIONS, SAT_DOMAINS

BASE_DIR = Path(__file__).resolve().parent
st.set_page_config(page_title="Tadabbur AI", page_icon="📘", layout="wide", initial_sidebar_state="expanded")

# Original repository logo is loaded from the public repository; local SVG is a resilient fallback.
LOGO_URL = "https://raw.githubusercontent.com/muhammed-saad-ahmed/Tadabbur-AI/main/assets/tadabbur_logo.png"

st.markdown("""
<style>
:root{--navy:#0b1730;--ink:#17233a;--muted:#718096;--teal:#0f9d8a;--teal2:#087d70;--line:#e4eaf1;--paper:#f6f8fb}
.stApp{background:var(--paper);color:var(--ink)}
.main .block-container{max-width:1240px;padding-top:1.6rem;padding-bottom:5rem}
[data-testid="stSidebar"]{background:var(--navy);min-width:290px;max-width:320px}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]{color:#eaf1fa}
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3{color:#fff!important}
[data-testid="stSidebar"] label{color:#c5d0df!important}
[data-testid="stSidebar"] [data-baseweb="select"]>div{background:#122443;color:#f5f8fc;border-color:#30425f}
[data-testid="stSidebar"] .stButton>button{background:var(--teal);color:white;border:0;border-radius:10px;font-weight:650}
[data-testid="stSidebar"] hr{border-color:#263956}
.main h1{color:var(--navy);font-weight:800;letter-spacing:-.045em}
.main h2,.main h3{color:var(--ink)}
[data-testid="stChatMessage"]{background:#fff;border:1px solid var(--line);border-radius:16px;padding:1rem;box-shadow:0 5px 18px #1426420a}
[data-testid="stChatInput"]>div{background:#fff;border:1px solid #d9e2ec;border-radius:15px;box-shadow:0 10px 28px #14264210}
[data-testid="stFileUploader"] section{background:white;border:1px dashed #c7d3e0;border-radius:12px}
[data-testid="stPlotlyChart"]{background:white;border:1px solid var(--line);border-radius:14px;padding:4px}
.hero-sub{color:#718096;font-size:1rem;margin-top:-.7rem}
.eyebrow{color:var(--teal2);font-weight:700;letter-spacing:.12em;text-transform:uppercase;font-size:.72rem}
.feature-card{background:white;border:1px solid var(--line);border-radius:14px;padding:16px 18px;height:100%}
.feature-card b{color:var(--navy)}
.small-note{font-size:.82rem;color:#8793a4}
div.stButton>button{border-radius:10px}
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state: st.session_state.messages = []
if "daily_count" not in st.session_state: st.session_state.daily_count = 0
if "usage_date" not in st.session_state: st.session_state.usage_date = str(date.today())
if st.session_state.usage_date != str(date.today()):
    st.session_state.daily_count = 0
    st.session_state.usage_date = str(date.today())

with st.sidebar:
    try:
        st.image(LOGO_URL, width=142)
    except Exception:
        st.image(str(BASE_DIR / "assets" / "tadabbur-mark.svg"), width=110)
    st.markdown("## Tadabbur AI")
    st.caption("Deeper than the surface")
    if st.button("＋  New learning session", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.divider()
    st.markdown("### Learning context")
    program = st.selectbox("Program", ["Pakistan Boards", "SAT"])
    if program == "Pakistan Boards":
        board = st.selectbox("Board", BOARDS)
        subject = st.selectbox("Subject", BOARD_SUBJECTS)
        level = st.selectbox("Class", ["9th", "10th", "11th", "12th"])
        domain = ""
    else:
        board = st.selectbox("SAT section", SAT_SECTIONS)
        subject = "SAT"
        level = st.selectbox("Preparation mode", ["SAT Preparation", "SAT Practice", "SAT Concept Review"])
        domain = st.selectbox("SAT domain", SAT_DOMAINS)
    language = st.selectbox("Answer language", LANGUAGES)
    style = st.selectbox("Explanation style", ANSWER_STYLES)
    st.divider()
    st.markdown("### Usage")
    # This is a per-session application guard, not a global account quota.
    allowance = 50
    used = min(st.session_state.daily_count, allowance)
    st.progress(used / allowance)
    st.caption(f"{used}/{allowance} AI requests in this session")
    st.caption("This local session indicator does not represent Groq's server-side quota.")
    st.divider()
    st.caption("Designed & developed by Muhammad Saad Ahmed")

st.markdown('<div class="eyebrow">Conceptual learning workspace</div>', unsafe_allow_html=True)
st.title("Tadabbur AI")
st.markdown('<div class="hero-sub">Ask → Understand → Visualize → Explore</div>', unsafe_allow_html=True)
st.divider()

if not st.session_state.messages:
    st.markdown("### What would you like to understand today?")
    cols = st.columns(3)
    for col, title, desc in zip(cols, ["Understand a concept", "Solve a question", "Explore a graph"], ["Build understanding from first principles.", "Work through academic problems step by step.", "Turn mathematical ideas into visual explanations."]):
        with col:
            st.markdown(f'<div class="feature-card"><b>{title}</b><p class="small-note">{desc}</p></div>', unsafe_allow_html=True)
    st.write("")

for idx, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        fig = graph_from_spec(msg.get("graph", {"kind": "none"}))
        if fig is not None: st.plotly_chart(fig, use_container_width=True, key=f"history_graph_{idx}")
        if msg["role"] == "assistant" and msg.get("content"):
            with st.expander("Continue learning from this answer"):
                actions = st.columns(4)
                prompts = ["Explain this more simply", "Give me another example", "Test my understanding with 3 short questions", "Create quick revision notes"]
                for col, label, action in zip(actions, ["Simpler", "Example", "Quiz me", "Revise"], prompts):
                    if col.button(label, key=f"learn_{idx}_{label}"):
                        st.session_state.pending_action = action
                        st.session_state.pending_context = msg["content"]
                        st.rerun()

pending = st.session_state.pop("pending_action", None)
pending_context = st.session_state.pop("pending_context", "")
if pending:
    prompt_text = f"{pending}. Use this previous explanation as context:\n{pending_context}"
else:
    prompt_text = ""

prompt_data = st.chat_input("Ask a question or upload an image / PDF…", accept_file="multiple", file_type=["jpg", "jpeg", "png", "webp", "pdf"], max_upload_size=MAX_FILE_MB)
if prompt_data or prompt_text:
    if prompt_data:
        question = (getattr(prompt_data, "text", "") or "").strip()
        uploaded = list(getattr(prompt_data, "files", []) or [])
    else:
        question, uploaded = prompt_text, []
    if len(uploaded) > MAX_FILES_PER_MESSAGE:
        st.error(f"You can attach up to {MAX_FILES_PER_MESSAGE} files at a time.")
        st.stop()
    if not question and not uploaded: st.stop()
    if not question: question = "Please analyze the uploaded material and teach me the key concepts."
    filenames = [f.name for f in uploaded]
    display = question + ("\n\n**Attachments:** " + ", ".join(filenames) if filenames else "")
    st.session_state.messages.append({"role": "user", "content": display})
    with st.chat_message("user"):
        st.markdown(display)
    with st.chat_message("assistant"):
        try:
            local = local_response(question) if not uploaded else None
            if local:
                result = {"answer": local, "graph": {"kind": "none"}}
            else:
                images, pdf_text, warnings = [], [], []
                for file in uploaded:
                    try:
                        img_list, extracted = process_upload(file)
                        images.extend(img_list)
                        if extracted: pdf_text.append(f"--- {file.name} ---\n{extracted}")
                    except Exception as exc:
                        warnings.append(f"{file.name}: {exc}")
                for warning in warnings: st.warning(warning)
                if uploaded and not images and not pdf_text:
                    raise ValueError("No readable content was extracted from the uploaded files. Please try a clearer file.")
                context = {"program": program, "board": board, "subject": subject, "level": level, "language": language, "style": style, "domain": domain}
                with st.spinner("Thinking through the concept…"):
                    result = ask_tutor(question, context, images, "\n\n".join(pdf_text), filenames, st.session_state.messages[:-1])
                    st.session_state.daily_count += 1
            answer = str(result.get("answer", "")).strip() or "I couldn't produce an answer. Please try again."
            graph = result.get("graph", {"kind": "none"})
            st.markdown(answer)
            fig = graph_from_spec(graph)
            if fig is not None: st.plotly_chart(fig, use_container_width=True)
            st.session_state.messages.append({"role": "assistant", "content": answer, "graph": graph})
        except Exception as exc:
            st.error(str(exc))
            st.info("Check your Groq API key in Streamlit secrets or your local .env file, then try again.")
