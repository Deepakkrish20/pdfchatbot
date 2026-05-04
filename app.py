#!/usr/bin/env python3
import os
import sys
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

# Add the current directory to sys.path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Suppress Streamlit warnings
os.environ["STREAMLIT_CLIENT_SHOW_ERROR_DETAILS"] = "false"

# Try to import backend components
try:
    from app.config import (
        CHUNK_OVERLAP,
        CHUNK_SIZE,
        EMBEDDING_MODEL,
        LLM_MODEL,
        SUMMARIZATION_MODEL,
        VECTOR_STORE_DIR,
    )
    from app.pdf_loader import load_pdf
    from app.qa_chain import RAGChain
    from app.summarizer import DocumentSummarizer
    from app.text_splitter import split_text_into_chunks
    from app.vector_store import VectorStoreManager
except ImportError as e:
    st.error(f"Backend components not found: {e}")
    st.stop()

st.set_page_config(
    page_title="PDF AI Assistant",
    page_icon=" ",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    :root {
        --bg-base: #05060A;
        --bg-layer: #0B0F1A;
        --bg-panel: #0F172A;
        --accent: #8B5CF6;
        --accent-soft: #7C3AED;
        --text-main: #FFFFFF;
        --text-muted: #94A3B8;
        --line-soft: rgba(139, 92, 246, 0.25);
        --line-muted: rgba(148, 163, 184, 0.18);
        --shadow-main: 0 18px 38px rgba(0, 0, 0, 0.5);
        --radius-lg: 22px;
        --radius-md: 14px;
        --speed: 0.2s;
    }

    #MainMenu, header, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {
        visibility: hidden !important;
        display: none !important;
    }

    .stApp {
        color: var(--text-main);
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        background:
            radial-gradient(1200px 580px at 18% -10%, rgba(124, 58, 237, 0.23), transparent 70%),
            radial-gradient(900px 500px at 86% -5%, rgba(139, 92, 246, 0.15), transparent 74%),
            var(--bg-base);
    }

    [data-testid="stAppViewContainer"] {
        background: transparent;
    }

    .stApp::before {
        content: "";
        position: fixed;
        inset: 0;
        pointer-events: none;
        background-image:
            radial-gradient(rgba(255, 255, 255, 0.16) 0.8px, transparent 0.8px);
        background-size: 56px 56px;
        opacity: 0.16;
        animation: float-stars 10s linear infinite;
        z-index: 0;
    }

    .stApp::after {
        content: "";
        position: fixed;
        inset: 0;
        pointer-events: none;
        background-image: repeating-linear-gradient(
            90deg,
            transparent 0px,
            transparent 86px,
            rgba(139, 92, 246, 0.2) 87px,
            transparent 89px
        );
        animation: sparkle-fall 6s linear infinite;
        opacity: 0.4;
        z-index: 0;
    }

    @keyframes float-stars {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-8px); }
        100% { transform: translateY(0px); }
    }

    @keyframes sparkle-fall {
        0% { transform: translateY(-40px); }
        100% { transform: translateY(40px); }
    }

    [data-testid="stMainBlockContainer"] {
        position: relative;
        z-index: 1;
        max-width: 1220px;
        padding-top: 1.2rem;
        padding-bottom: 2.1rem;
    }

    [data-testid="stSidebar"] {
        background: rgba(11, 15, 26, 0.95) !important;
        border-right: 1px solid rgba(124, 58, 237, 0.28);
        transition: transform 0.24s ease, margin-left 0.24s ease !important;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.1rem;
    }

    .sidebar-logo {
        font-size: 1.06rem;
        font-weight: 700;
        letter-spacing: 0.03em;
        margin-bottom: 1rem;
    }

    .sidebar-nav-title {
        color: var(--text-muted);
        font-size: 0.7rem;
        margin-bottom: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 0.09em;
    }

    .nav-item {
        border: 1px solid transparent;
        border-radius: 11px;
        padding: 0.58rem 0.72rem;
        margin-bottom: 0.42rem;
        color: var(--text-muted);
        transition: all var(--speed) ease;
        font-size: 0.88rem;
        background: transparent;
    }

    .nav-item.active {
        color: var(--text-main);
        border-color: var(--line-soft);
        background: rgba(139, 92, 246, 0.13);
        box-shadow: 0 0 0 1px rgba(124, 58, 237, 0.12), 0 0 20px rgba(124, 58, 237, 0.18);
    }

    .topbar {
        background: rgba(11, 15, 26, 0.88);
        border: 1px solid var(--line-muted);
        border-radius: var(--radius-md);
        padding: 0.8rem 0.9rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.95rem;
        box-shadow: var(--shadow-main);
        backdrop-filter: blur(8px);
    }

    [data-testid="stSidebar"] [data-testid="stButton"] button {
        text-align: left !important;
        justify-content: flex-start !important;
        border-radius: 10px !important;
        margin-bottom: 0.32rem !important;
    }

    .navbar-row {
        display: flex;
        gap: 0.5rem;
        align-items: center;
        margin-bottom: 0.75rem;
        flex-wrap: wrap;
    }

    .nav-chip {
        border: 1px solid var(--line-muted);
        border-radius: 999px;
        color: var(--text-muted);
        padding: 0.3rem 0.65rem;
        font-size: 0.73rem;
        background: rgba(15, 23, 42, 0.52);
    }

    .topbar-left {
        display: flex;
        align-items: center;
        gap: 0.65rem;
    }

    .topbar-title {
        font-size: 1.08rem;
        font-weight: 600;
        color: var(--text-main);
    }

    .topbar-badge {
        border: 1px solid var(--line-soft);
        border-radius: 999px;
        padding: 0.3rem 0.66rem;
        font-size: 0.72rem;
        color: #D8B4FE;
        background: rgba(139, 92, 246, 0.1);
    }

    .hero-line {
        color: var(--text-main);
        font-size: 2rem;
        font-weight: 500;
        margin: 0.35rem 0 0.3rem;
        letter-spacing: 0.01em;
    }

    .hero-sub {
        color: var(--text-muted);
        font-size: 0.93rem;
        margin: 0 0 0.9rem;
    }

    .mode-strip {
        display: flex;
        gap: 0.5rem;
        flex-wrap: wrap;
        margin-bottom: 0.9rem;
    }

    .mode-pill {
        border: 1px solid var(--line-muted);
        border-radius: 999px;
        padding: 0.36rem 0.72rem;
        color: var(--text-muted);
        font-size: 0.78rem;
        transition: all var(--speed) ease;
        background: rgba(15, 23, 42, 0.45);
    }

    .mode-pill.active {
        color: var(--text-main);
        border-color: var(--line-soft);
        background: rgba(139, 92, 246, 0.15);
    }

    .chat-shell {
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid var(--line-soft);
        border-radius: var(--radius-lg);
        padding: 1.05rem;
        box-shadow: 0 0 0 1px rgba(124, 58, 237, 0.08), var(--shadow-main);
        backdrop-filter: blur(12px);
    }

    .thinking {
        font-size: 0.82rem;
        color: #93C5FD;
        margin-top: 0.3rem;
    }

    .chat-scroll {
        min-height: 220px;
        max-height: 460px;
        overflow-y: auto;
        padding: 0.25rem 0.2rem 0.6rem;
    }

    .bubble-row {
        display: flex;
        width: 100%;
        margin: 0.42rem 0;
    }

    .bubble-row.user { justify-content: flex-end; }
    .bubble-row.bot { justify-content: flex-start; }

    .bubble {
        max-width: 78%;
        border-radius: 14px;
        font-size: 0.93rem;
        line-height: 1.48;
        padding: 0.72rem 0.88rem;
        word-break: break-word;
    }

    .bubble.user {
        background: rgba(236, 72, 153, 0.2);
        border: 1px solid rgba(236, 72, 153, 0.45);
        color: var(--text-main);
    }

    .bubble.bot {
        background: rgba(37, 99, 235, 0.15);
        border: 1px solid rgba(59, 130, 246, 0.4);
        color: var(--text-muted);
    }

    .empty-state {
        text-align: center;
        color: var(--text-muted);
        padding: 2rem 1rem 1.6rem;
        font-size: 0.93rem;
    }

    .empty-state strong {
        color: #C4B5FD;
        font-weight: 500;
    }

    .stTextInput input {
        background: rgba(11, 15, 26, 0.84) !important;
        border: 1px solid rgba(139, 92, 246, 0.3) !important;
        color: var(--text-main) !important;
        border-radius: 14px !important;
        padding: 0.78rem 0.95rem !important;
        transition: all var(--speed) ease !important;
    }

    .stTextInput input:focus {
        border-color: rgba(139, 92, 246, 0.62) !important;
        box-shadow: 0 0 0 1px rgba(139, 92, 246, 0.35), 0 0 18px rgba(124, 58, 237, 0.2) !important;
    }

    [data-testid="stButton"] button {
        border-radius: 11px !important;
        border: 1px solid var(--line-soft) !important;
        background: rgba(139, 92, 246, 0.11) !important;
        color: var(--text-main) !important;
        transition: all var(--speed) ease !important;
        font-weight: 500 !important;
    }

    [data-testid="stButton"] button:hover {
        background: rgba(139, 92, 246, 0.18) !important;
        box-shadow: 0 0 14px rgba(124, 58, 237, 0.16);
        transform: translateY(-1px);
    }

    [data-testid="stFileUploader"] section {
        background: rgba(11, 15, 26, 0.72) !important;
        border: 1px dashed rgba(139, 92, 246, 0.42) !important;
        border-radius: 12px !important;
    }

    .doc-meta {
        background: rgba(11, 15, 26, 0.68);
        border: 1px solid var(--line-muted);
        border-radius: 12px;
        padding: 0.85rem;
        color: var(--text-muted);
        font-size: 0.82rem;
        margin-top: 0.7rem;
    }

    .footer-wrap {
        margin-top: 1.1rem;
        border-top: 1px solid var(--line-muted);
        padding-top: 0.85rem;
        color: var(--text-muted);
        font-size: 0.78rem;
        display: flex;
        justify-content: space-between;
        gap: 0.6rem;
        flex-wrap: wrap;
    }

    @media (max-width: 860px) {
        .bubble { max-width: 92%; }
        .hero-line { font-size: 1.4rem; }
        [data-testid="stMainBlockContainer"] {
            padding-left: 0.8rem;
            padding-right: 0.8rem;
        }
    }
</style>
""",
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "pdf_loaded" not in st.session_state:
    st.session_state.pdf_loaded = False
if "active_nav" not in st.session_state:
    st.session_state.active_nav = "Home"


def process_file(uploaded_file):
    temp_dir = Path("data/uploads")
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp_path = temp_dir / uploaded_file.name
    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    with st.spinner("Preparing document intelligence..."):
        pdf_text = load_pdf(str(temp_path))
        if not pdf_text:
            st.error("Failed to extract content.")
            return False

        text_chunks = split_text_into_chunks(
            pdf_text,
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
        )
        store_path = VECTOR_STORE_DIR / "faiss_index"
        vm = VectorStoreManager(embedding_model=EMBEDDING_MODEL, store_path=store_path)
        vm.create_vector_store(text_chunks)

        st.session_state.rag_chain = RAGChain(vm, llm_model=LLM_MODEL)
        st.session_state.summarizer = DocumentSummarizer(model_name=SUMMARIZATION_MODEL)
        st.session_state.pdf_text = pdf_text
        st.session_state.pdf_filename = uploaded_file.name
        st.session_state.pdf_loaded = True
        return True


def handle_uploaded_pdf(uploaded_pdf):
    """Shared upload handler for sidebar and main area controls."""
    if uploaded_pdf is None:
        st.warning("Please choose a PDF first.")
        return
    if process_file(uploaded_pdf):
        st.session_state.messages = []
        st.session_state.active_nav = "Ask Questions"
        st.success("PDF uploaded, stored, and ready for Q&A.")
        time.sleep(0.7)
        st.rerun()


def ai_query(text):
    if not st.session_state.get("rag_chain"):
        return "Please upload a PDF document first."
    try:
        res = st.session_state.rag_chain.query(text)
        return res.get("answer", "No answer found.")
    except Exception as e:
        return f"Query failed: {e}"


def summarize_document():
    if not st.session_state.get("summarizer") or not st.session_state.get("pdf_text"):
        return "Please upload a PDF document first."
    try:
        return st.session_state.summarizer.summarize(st.session_state.pdf_text)
    except Exception as e:
        return f"Summary failed: {e}"


def submit_question(question):
    question = question.strip()
    if not question:
        return
    st.session_state.messages.append({"role": "user", "content": question})
    with st.spinner("Assistant is thinking..."):
        answer = ai_query(question)
    st.session_state.messages.append({"role": "bot", "content": answer})
    st.rerun()


with st.sidebar:
    st.markdown("<div class='sidebar-logo'>PDF AI Assistant</div>", unsafe_allow_html=True)
    st.markdown("<div class='sidebar-nav-title'>Workspace</div>", unsafe_allow_html=True)

    nav_cols = st.columns(1)
    with nav_cols[0]:
        for label in ["Home", "Upload PDF", "Ask Questions", "Summary"]:
            button_type = "primary" if st.session_state.active_nav == label else "secondary"
            if st.button(label, key=f"nav_{label}", use_container_width=True, type=button_type):
                st.session_state.active_nav = label
                st.rerun()

    st.markdown("<div style='height:0.4rem'></div>", unsafe_allow_html=True)
    if st.session_state.pdf_loaded:
        st.markdown(
            f"<div class='doc-meta'><strong>Active document</strong><br>{st.session_state.pdf_filename}</div>",
            unsafe_allow_html=True,
        )
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

menu_col, close_col = st.columns([1, 1])
with menu_col:
    if st.button("☰", key="menu_open_btn", use_container_width=True):
        components.html(
            """
            <script>
                const btn = window.parent.document.querySelector('[data-testid="collapsedControl"]');
                if (btn) { btn.click(); }
            </script>
            """,
            height=0,
        )
with close_col:
    if st.button("✕", key="menu_close_btn", use_container_width=True):
        components.html(
            """
            <script>
                const btn = window.parent.document.querySelector('[data-testid="collapsedControl"]');
                if (btn) { btn.click(); }
            </script>
            """,
            height=0,
        )

status_text = "Document Active" if st.session_state.pdf_loaded else "Awaiting PDF"
st.markdown(
    f"""
<div class="topbar">
    <div class="topbar-left">
        <div class="topbar-title">PDF AI Assistant</div>
    </div>
    <div class="topbar-badge">{status_text}</div>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="navbar-row">
  <div class="nav-chip">Home</div>
  <div class="nav-chip">Upload</div>
  <div class="nav-chip">Chat</div>
  <div class="nav-chip">Summary</div>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown("<h1 class='hero-line'>Smart Assistant Workspace</h1>", unsafe_allow_html=True)
st.markdown(
    "<p class='hero-sub'>Ask, summarize, and explore your PDF with a focused AI interface.</p>",
    unsafe_allow_html=True,
)

st.markdown(
    "<p style='color:#C4B5FD;font-size:0.83rem;margin:0.1rem 0 0.55rem 0;'>Upload PDF</p>",
    unsafe_allow_html=True,
)
home_upload = st.file_uploader(
    "Choose PDF file",
    type="pdf",
    key="pdf_upload_home",
    help="Upload and process from main area.",
)
home_upload_clicked = st.button(
    "Upload & Process PDF",
    key="process_pdf_btn_home",
    use_container_width=True,
    disabled=home_upload is None,
)
if home_upload_clicked:
    handle_uploaded_pdf(home_upload)

st.markdown(
    """
<div class="mode-strip">
    <div class="mode-pill active">General</div>
    <div class="mode-pill">Document</div>
    <div class="mode-pill">Summary</div>
    <div class="mode-pill">Context Search</div>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown("<div class='chat-shell'><div class='chat-scroll'>", unsafe_allow_html=True)
if not st.session_state.messages:
    st.markdown(
        "<div class='empty-state'><strong>Ready for analysis.</strong><br>Upload a PDF and ask your first question.</div>",
        unsafe_allow_html=True,
    )
else:
    for msg in st.session_state.messages:
        role = "user" if msg["role"] == "user" else "bot"
        st.markdown(
            f"<div class='bubble-row {role}'><div class='bubble {role}'>{msg['content']}</div></div>",
            unsafe_allow_html=True,
        )
st.markdown("</div>", unsafe_allow_html=True)

with st.form("chat_input_form", clear_on_submit=True):
    input_col, send_col = st.columns([8, 1.6])
    with input_col:
        user_q_form = st.text_input(
            "Ask a question",
            key="user_q_form",
            placeholder="Message PDF AI Assistant...",
            label_visibility="collapsed",
            disabled=not st.session_state.pdf_loaded,
        )
    with send_col:
        send_clicked = st.form_submit_button(
            "Send",
            use_container_width=True,
            disabled=not st.session_state.pdf_loaded,
        )
if send_clicked:
    submit_question(user_q_form)
st.markdown("</div>", unsafe_allow_html=True)

bottom_left, bottom_right = st.columns([1, 1])
with bottom_left:
    if st.button("Summarize Document", key="summary_btn", use_container_width=True, disabled=not st.session_state.pdf_loaded):
        summary = summarize_document()
        st.session_state.messages.append({"role": "bot", "content": summary})
        st.session_state.active_nav = "Summary"
        st.rerun()
with bottom_right:
    if st.button("Switch To Ask Mode", key="ask_flow", use_container_width=True, disabled=not st.session_state.pdf_loaded):
        st.session_state.active_nav = "Ask Questions"
        st.info("Use the input area above to ask document questions.")

if not st.session_state.pdf_loaded:
    st.caption("Upload and process a PDF to enable ask/summarize features.")

st.markdown(
    """
<div class="footer-wrap">
    <span>PDF AI Assistant • Intelligent Document Chat</span>
    <span>Secure local processing • Streamlit • RAG Pipeline</span>
</div>
""",
    unsafe_allow_html=True,
)
