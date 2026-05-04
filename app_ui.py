#!/usr/bin/env python3
"""
Premium Streamlit UI for PDF AI Assistant
Deep Blue Glass-Panel Design (2026 Style)
"""

import streamlit as st
import sys
import warnings
from pathlib import Path
from typing import Optional

# Suppress warnings
warnings.filterwarnings("ignore")

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.config import (
    DEFAULT_PDF_PATH,
    EMBEDDING_MODEL,
    LLM_MODEL,
    SUMMARIZATION_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    TOP_K_RETRIEVAL,
    VECTOR_STORE_DIR,
)
from app.pdf_loader import load_pdf
from app.text_splitter import split_text_into_chunks
from app.vector_store import VectorStoreManager
from app.qa_chain import RAGChain
from app.summarizer import DocumentSummarizer

# ============================================================================
# STREAMLIT CONFIG
# ============================================================================

st.set_page_config(
    page_title="PDF AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================================
# CUSTOM CSS - PREMIUM DEEP BLUE GLASS PANEL DESIGN
# ============================================================================

custom_css = """
<style>
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }

    /* ========== ANIMATED BACKGROUND ========== */
    .main {
        background: #020C1B;
        color: #FFFFFF;
        position: relative;
        overflow: hidden;
    }

    /* Dotted grid overlay */
    .main::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background-image: radial-gradient(circle, rgba(30, 144, 255, 0.1) 1px, transparent 1px);
        background-size: 40px 40px;
        pointer-events: none;
        z-index: 0;
    }

    [data-testid="stAppViewContainer"] {
        background: #020C1B;
        position: relative;
        z-index: 1;
    }

    [data-testid="stSidebar"] {
        background: rgba(10, 22, 40, 0.8);
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(30, 144, 255, 0.15);
    }

    /* ========== REMOVE DEFAULTS ========== */
    footer {
        display: none !important;
    }

    #MainMenu {
        display: none !important;
    }

    header {
        display: none !important;
    }

    [data-testid="stToolbar"] {
        display: none !important;
    }

    /* ========== TYPOGRAPHY ========== */
    body {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', sans-serif;
        background-color: #020C1B;
        color: #FFFFFF;
    }

    h1, h2, h3, h4, h5, h6 {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', sans-serif;
        font-weight: 500;
        letter-spacing: 0.5px;
    }

    /* ========== GLASS PANEL CONTAINER ========== */
    .glass-panel {
        background: rgba(10, 25, 47, 0.4);
        backdrop-filter: blur(15px);
        border: 1.5px solid rgba(30, 144, 255, 0.25);
        border-radius: 24px;
        padding: 24px;
        margin: 12px 0;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3),
                    0 0 30px rgba(30, 144, 255, 0.15),
                    inset 0 1px 0 rgba(255, 255, 255, 0.1);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }

    .glass-panel::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(30, 144, 255, 0.1) 0%, transparent 70%);
        pointer-events: none;
        animation: float-animation 6s ease-in-out infinite;
    }

    .glass-panel:hover {
        border-color: rgba(30, 144, 255, 0.5);
        box-shadow: 0 12px 50px rgba(30, 144, 255, 0.25),
                    0 0 50px rgba(30, 144, 255, 0.2),
                    inset 0 1px 0 rgba(255, 255, 255, 0.15);
        transform: translateY(-2px);
    }

    /* ========== WAVEFORM VISUALIZATION ========== */
    .waveform-container {
        display: flex;
        align-items: flex-end;
        justify-content: center;
        gap: 4px;
        height: 120px;
        margin: 24px 0;
        padding: 20px;
        background: rgba(30, 144, 255, 0.05);
        border-radius: 16px;
        border: 1px solid rgba(30, 144, 255, 0.15);
        backdrop-filter: blur(10px);
    }

    .wave-bar {
        width: 3px;
        background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.3) 100%);
        border-radius: 2px;
        box-shadow: 0 0 10px rgba(30, 144, 255, 0.4);
        flex-grow: 1;
    }

    .wave-bar:nth-child(1) { animation: wave-pulse-1 1.2s ease-in-out infinite; }
    .wave-bar:nth-child(2) { animation: wave-pulse-2 1.2s ease-in-out infinite 0.1s; }
    .wave-bar:nth-child(3) { animation: wave-pulse-1 1.2s ease-in-out infinite 0.2s; }
    .wave-bar:nth-child(4) { animation: wave-pulse-3 1.2s ease-in-out infinite 0.3s; }
    .wave-bar:nth-child(5) { animation: wave-pulse-2 1.2s ease-in-out infinite 0.4s; }
    .wave-bar:nth-child(6) { animation: wave-pulse-1 1.2s ease-in-out infinite 0.5s; }
    .wave-bar:nth-child(7) { animation: wave-pulse-3 1.2s ease-in-out infinite 0.6s; }
    .wave-bar:nth-child(8) { animation: wave-pulse-2 1.2s ease-in-out infinite 0.7s; }
    .wave-bar:nth-child(9) { animation: wave-pulse-1 1.2s ease-in-out infinite 0.8s; }

    /* ========== LOADING STATE ========== */
    .loading-indicator {
        display: inline-flex;
        gap: 4px;
        align-items: center;
    }

    .loading-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #1E90FF;
        animation: wave-pulse-1 1s ease-in-out infinite;
    }

    .loading-dot:nth-child(2) { animation-delay: 0.1s; }
    .loading-dot:nth-child(3) { animation-delay: 0.2s; }

    /* ========== CHAT MESSAGES ========== */
    .user-message {
        background: linear-gradient(135deg, rgba(30, 144, 255, 0.2), rgba(30, 144, 255, 0.1));
        border-left: 3px solid #1E90FF;
        border-radius: 12px;
        padding: 14px 16px;
        margin: 10px 0;
        margin-left: auto;
        margin-right: 0;
        max-width: 70%;
        word-wrap: break-word;
        color: #FFFFFF;
        box-shadow: 0 4px 12px rgba(30, 144, 255, 0.15),
                    0 0 20px rgba(30, 144, 255, 0.08);
        transition: all 0.3s ease;
        animation: fade-in-up 0.4s ease-out;
    }

    .user-message:hover {
        box-shadow: 0 6px 16px rgba(30, 144, 255, 0.2),
                    0 0 25px rgba(30, 144, 255, 0.12);
        transform: translateY(-2px);
    }

    .bot-message {
        background: rgba(10, 25, 47, 0.5);
        border: 1px solid rgba(30, 144, 255, 0.25);
        border-radius: 12px;
        padding: 14px 16px;
        margin: 10px 0;
        margin-right: auto;
        margin-left: 0;
        max-width: 70%;
        word-wrap: break-word;
        color: #A8B2D1;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3),
                    0 0 15px rgba(30, 144, 255, 0.05);
        transition: all 0.3s ease;
        animation: fade-in-up 0.4s ease-out;
    }

    .bot-message:hover {
        border-color: rgba(30, 144, 255, 0.35);
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.4),
                    0 0 20px rgba(30, 144, 255, 0.1);
    }

    .bot-message em {
        color: #1E90FF;
        font-style: italic;
        font-weight: 500;
    }

    /* ========== INPUT FIELDS ========== */
    input[type="text"],
    input[type="password"],
    textarea,
    [data-testid="stTextInput"] input {
        background: rgba(10, 25, 47, 0.6) !important;
        border: 1px solid rgba(30, 144, 255, 0.2) !important;
        color: #FFFFFF !important;
        border-radius: 10px !important;
        padding: 12px 14px !important;
        font-family: inherit;
        transition: all 0.3s ease !important;
        font-size: 14px !important;
    }

    input[type="text"]:focus,
    input[type="password"]:focus,
    textarea:focus,
    [data-testid="stTextInput"] input:focus {
        border-color: #1E90FF !important;
        background: rgba(10, 25, 47, 0.8) !important;
        box-shadow: 0 0 0 3px rgba(30, 144, 255, 0.2), 
                    0 0 15px rgba(30, 144, 255, 0.3) !important;
        outline: none !important;
    }

    [data-testid="stTextInput"] input::placeholder {
        color: #667799 !important;
        font-weight: 400;
    }

    /* ========== BUTTONS ========== */
    button,
    [data-testid="stButton"] button {
        background: linear-gradient(135deg, rgba(30, 144, 255, 0.2), rgba(30, 144, 255, 0.1)) !important;
        border: 1px solid rgba(30, 144, 255, 0.4) !important;
        color: #FFFFFF !important;
        border-radius: 10px !important;
        padding: 10px 20px !important;
        font-weight: 500 !important;
        cursor: pointer !important;
        transition: all 0.3s ease !important;
        font-family: inherit;
    }

    button:hover,
    [data-testid="stButton"] button:hover {
        background: linear-gradient(135deg, rgba(30, 144, 255, 0.5), rgba(30, 144, 255, 0.3)) !important;
        border-color: #1E90FF !important;
        box-shadow: 0 0 25px rgba(30, 144, 255, 0.4), 
                    0 0 50px rgba(30, 144, 255, 0.15) !important;
        transform: translateY(-2px);
    }

    button:active,
    [data-testid="stButton"] button:active {
        transform: scale(0.98) translateY(0);
        box-shadow: 0 0 15px rgba(30, 144, 255, 0.3) !important;
    }

    /* ========== FILE UPLOADER ========== */
    [data-testid="stFileUploader"] {
        border-radius: 12px !important;
    }

    [data-testid="stFileUploader"] section {
        background: rgba(30, 144, 255, 0.05) !important;
        border: 2px dashed rgba(30, 144, 255, 0.3) !important;
        border-radius: 12px !important;
        padding: 25px !important;
        transition: all 0.3s ease !important;
    }

    [data-testid="stFileUploader"] section:hover {
        border-color: rgba(30, 144, 255, 0.6) !important;
        background: rgba(30, 144, 255, 0.12) !important;
        box-shadow: 0 0 25px rgba(30, 144, 255, 0.15) !important;
    }

    [data-testid="stFileUploader"] section:focus-within {
        border-color: #1E90FF !important;
        background: rgba(30, 144, 255, 0.15) !important;
    }

    /* ========== SIDEBAR ELEMENTS ========== */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0A1628 0%, #050F1B 100%);
    }

    [data-testid="stSidebar"] section {
        background: transparent !important;
    }

    /* ========== EXPANDER ========== */
    [data-testid="stExpander"] {
        background: rgba(10, 25, 47, 0.5) !important;
        border: 1px solid rgba(30, 144, 255, 0.15) !important;
        border-radius: 10px !important;
    }

    [data-testid="stExpander"] button {
        color: #A8B2D1 !important;
    }

    /* ========== METRIC ========== */
    [data-testid="stMetric"] {
        background: rgba(10, 25, 47, 0.4);
        border: 1px solid rgba(30, 144, 255, 0.15);
        border-radius: 10px;
        padding: 16px;
    }

    /* ========== TABS ========== */
    [data-testid="stTabs"] {
        background: transparent;
    }

    [role="tab"] {
        background: transparent !important;
        border-bottom: 2px solid transparent !important;
        color: #A8B2D1 !important;
        transition: all 0.3s ease !important;
    }

    [role="tab"]:hover {
        border-bottom-color: #1E90FF !important;
        color: #FFFFFF !important;
    }

    [role="tab"][aria-selected="true"] {
        border-bottom-color: #1E90FF !important;
        color: #FFFFFF !important;
    }

    /* ========== SCROLLBAR ========== */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }

    ::-webkit-scrollbar-track {
        background: rgba(30, 144, 255, 0.05);
    }

    ::-webkit-scrollbar-thumb {
        background: rgba(30, 144, 255, 0.3);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: rgba(30, 144, 255, 0.5);
    }

    /* ========== UTILITY CLASSES ========== */
    .title-gradient {
        background: linear-gradient(135deg, #FFFFFF, #A8B2D1);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .accent-text {
        color: #1E90FF;
    }

    .subtle-text {
        color: #8899BB;
    }

    /* ========== ANIMATION KEYFRAMES ========== */
    @keyframes gentle-glow {
        0%, 100% {
            box-shadow: 0 0 20px rgba(30, 144, 255, 0.2),
                        0 0 40px rgba(30, 144, 255, 0.1),
                        inset 0 0 20px rgba(30, 144, 255, 0.05);
        }
        50% {
            box-shadow: 0 0 40px rgba(30, 144, 255, 0.4),
                        0 0 60px rgba(30, 144, 255, 0.2),
                        inset 0 0 30px rgba(30, 144, 255, 0.1);
        }
    }

    @keyframes wave-pulse-1 {
        0%, 100% { height: 80%; opacity: 0.6; }
        50% { height: 40%; opacity: 0.3; }
    }

    @keyframes wave-pulse-2 {
        0%, 100% { height: 60%; opacity: 0.5; }
        50% { height: 20%; opacity: 0.2; }
    }

    @keyframes wave-pulse-3 {
        0%, 100% { height: 70%; opacity: 0.55; }
        50% { height: 35%; opacity: 0.25; }
    }

    @keyframes fade-in-up {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes float-animation {
        0%, 100% {
            transform: translateY(0px);
        }
        50% {
            transform: translateY(-10px);
        }
    }

    .pulse-glow {
        animation: gentle-glow 3s ease-in-out infinite;
    }

    /* ========== RESPONSIVE ========== */
    @media (max-width: 768px) {
        .user-message,
        .bot-message {
            max-width: 85%;
        }

        .glass-panel {
            padding: 16px;
        }
    }
</style>
"""

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pdf_loaded" not in st.session_state:
    st.session_state.pdf_loaded = False

if "pdf_text" not in st.session_state:
    st.session_state.pdf_text = None

if "vector_store_manager" not in st.session_state:
    st.session_state.vector_store_manager = None

if "rag_chain" not in st.session_state:
    st.session_state.rag_chain = None

if "summarizer" not in st.session_state:
    st.session_state.summarizer = None

if "pdf_filename" not in st.session_state:
    st.session_state.pdf_filename = None

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


def render_waveform():
    """Render animated waveform visualization."""
    waveform_html = """
    <div style="text-align: center; padding: 20px 0;">
        <div style="display: flex; align-items: flex-end; justify-content: center; gap: 4px; height: 100px;">
    """
    
    for i in range(9):
        waveform_html += f"""
            <div style="width: 3px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.3) 100%);
                        border-radius: 2px; box-shadow: 0 0 10px rgba(30, 144, 255, 0.4);
                        animation: wave-pulse-{((i % 3) + 1)} 1.2s ease-in-out infinite {i * 0.1}s;">
            </div>
        """
    
    waveform_html += """
        </div>
    </div>
    """
    return waveform_html


def load_pdf_backend(file_path: str) -> bool:
    """Load PDF and initialize all backend components."""
    try:
        # Load PDF
        pdf_text = load_pdf(file_path)
        if not pdf_text:
            st.error("❌ Failed to extract text from PDF")
            return False

        # Split text
        text_chunks = split_text_into_chunks(
            pdf_text, chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
        )

        # Create vector store
        store_path = VECTOR_STORE_DIR / "faiss_index"
        vector_store_manager = VectorStoreManager(
            embedding_model=EMBEDDING_MODEL, store_path=store_path
        )
        vector_store_manager.create_vector_store(text_chunks)

        # Initialize RAG chain
        rag_chain = RAGChain(vector_store_manager, llm_model=LLM_MODEL)

        # Initialize summarizer
        summarizer = DocumentSummarizer(model_name=SUMMARIZATION_MODEL)

        # Save to session state
        st.session_state.pdf_text = pdf_text
        st.session_state.vector_store_manager = vector_store_manager
        st.session_state.rag_chain = rag_chain
        st.session_state.summarizer = summarizer
        st.session_state.pdf_loaded = True

        return True

    except Exception as e:
        st.error(f"❌ Error loading PDF: {e}")
        return False


def get_answer(question: str) -> str:
    """Get answer from RAG chain."""
    try:
        if not st.session_state.rag_chain:
            return "❌ Please load a PDF first"

        result = st.session_state.rag_chain.query(question)
        return result.get("answer", "No answer found")

    except Exception as e:
        return f"❌ Error: {str(e)}"


def get_summary() -> str:
    """Get summary from document."""
    try:
        if not st.session_state.summarizer or not st.session_state.pdf_text:
            return "❌ Please load a PDF first"

        summary = st.session_state.summarizer.summarize(st.session_state.pdf_text)
        return summary if summary else "❌ Could not generate summary"

    except Exception as e:
        return f"❌ Error: {str(e)}"


# ============================================================================
# INJECT CUSTOM CSS
# ============================================================================

st.markdown(custom_css, unsafe_allow_html=True)

# ============================================================================
# SIDEBAR
# ============================================================================

with st.sidebar:
    st.markdown(
        '<div style="margin-bottom: 30px;"><h1 style="font-size: 24px; margin: 0;">🤖</h1></div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<h2 style="font-size: 18px; font-weight: 600; margin: 0 0 8px 0;">PDF AI Assistant</h2>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<p style="color: #8899BB; font-size: 13px; margin: 0 0 20px 0;">Powered by RAG</p>',
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown(
        '<p style="font-size: 12px; font-weight: 600; color: #A8B2D1; margin: 20px 0 10px 0;">📄 PDF UPLOAD</p>',
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Upload a PDF file",
        type="pdf",
        label_visibility="collapsed",
        key="pdf_upload",
    )

    if uploaded_file is not None:
        if st.button("Load PDF", use_container_width=True):
            with st.spinner(""):
                loading_html = """
                <div style="text-align: center; padding: 30px; background: rgba(30, 144, 255, 0.05); 
                            border: 1px solid rgba(30, 144, 255, 0.15); border-radius: 12px; margin: 10px 0;">
                    <div style="display: flex; align-items: flex-end; justify-content: center; gap: 3px; height: 80px; margin-bottom: 15px;">
                        <div style="width: 2px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.2) 100%);
                                    border-radius: 1px; animation: wave-pulse-1 1.2s ease-in-out infinite;"></div>
                        <div style="width: 2px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.2) 100%);
                                    border-radius: 1px; animation: wave-pulse-2 1.2s ease-in-out infinite 0.1s;"></div>
                        <div style="width: 2px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.2) 100%);
                                    border-radius: 1px; animation: wave-pulse-1 1.2s ease-in-out infinite 0.2s;"></div>
                        <div style="width: 2px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.2) 100%);
                                    border-radius: 1px; animation: wave-pulse-3 1.2s ease-in-out infinite 0.3s;"></div>
                        <div style="width: 2px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.2) 100%);
                                    border-radius: 1px; animation: wave-pulse-2 1.2s ease-in-out infinite 0.4s;"></div>
                        <div style="width: 2px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.2) 100%);
                                    border-radius: 1px; animation: wave-pulse-1 1.2s ease-in-out infinite 0.5s;"></div>
                        <div style="width: 2px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.2) 100%);
                                    border-radius: 1px; animation: wave-pulse-3 1.2s ease-in-out infinite 0.6s;"></div>
                    </div>
                    <p style="color: #1E90FF; font-size: 11px; font-weight: 600; margin: 0;">Loading PDF and initializing AI...</p>
                </div>
                """
                st.markdown(loading_html, unsafe_allow_html=True)
                
                # Save uploaded file temporarily
                temp_path = f"/tmp/{uploaded_file.name}"
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                if load_pdf_backend(temp_path):
                    st.session_state.pdf_filename = uploaded_file.name
                    st.success(f"✅ PDF loaded successfully!")
                    st.session_state.messages = []  # Clear chat

    # Auto-load sample.pdf if exists
    if not st.session_state.pdf_loaded and DEFAULT_PDF_PATH.exists():
        st.markdown(
            '<p style="font-size: 12px; color: #8899BB; margin: 15px 0 10px 0;">or</p>',
            unsafe_allow_html=True,
        )
        if st.button("📚 Load Sample PDF", use_container_width=True):
            with st.spinner(""):
                loading_html = """
                <div style="text-align: center; padding: 30px; background: rgba(30, 144, 255, 0.05); 
                            border: 1px solid rgba(30, 144, 255, 0.15); border-radius: 12px; margin: 10px 0;">
                    <div style="display: flex; align-items: flex-end; justify-content: center; gap: 3px; height: 80px; margin-bottom: 15px;">
                        <div style="width: 2px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.2) 100%);
                                    border-radius: 1px; animation: wave-pulse-1 1.2s ease-in-out infinite;"></div>
                        <div style="width: 2px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.2) 100%);
                                    border-radius: 1px; animation: wave-pulse-2 1.2s ease-in-out infinite 0.1s;"></div>
                        <div style="width: 2px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.2) 100%);
                                    border-radius: 1px; animation: wave-pulse-1 1.2s ease-in-out infinite 0.2s;"></div>
                        <div style="width: 2px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.2) 100%);
                                    border-radius: 1px; animation: wave-pulse-3 1.2s ease-in-out infinite 0.3s;"></div>
                        <div style="width: 2px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.2) 100%);
                                    border-radius: 1px; animation: wave-pulse-2 1.2s ease-in-out infinite 0.4s;"></div>
                        <div style="width: 2px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.2) 100%);
                                    border-radius: 1px; animation: wave-pulse-1 1.2s ease-in-out infinite 0.5s;"></div>
                        <div style="width: 2px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.2) 100%);
                                    border-radius: 1px; animation: wave-pulse-3 1.2s ease-in-out infinite 0.6s;"></div>
                    </div>
                    <p style="color: #1E90FF; font-size: 11px; font-weight: 600; margin: 0;">Initializing Sample PDF...</p>
                </div>
                """
                st.markdown(loading_html, unsafe_allow_html=True)
                
                if load_pdf_backend(str(DEFAULT_PDF_PATH)):
                    st.session_state.pdf_filename = "sample.pdf"
                    st.success("✅ Sample PDF loaded!")
                    st.session_state.messages = []

    st.divider()

    # Status indicator
    if st.session_state.pdf_loaded:
        st.markdown(
            f'''
            <div style="background: rgba(30, 144, 255, 0.1); border: 1px solid rgba(30, 144, 255, 0.3); 
                        border-radius: 10px; padding: 12px; margin: 20px 0;">
                <p style="color: #1E90FF; font-size: 12px; font-weight: 600; margin: 0 0 6px 0;">✓ PDF LOADED</p>
                <p style="color: #A8B2D1; font-size: 12px; margin: 0;">{st.session_state.pdf_filename}</p>
            </div>
            ''',
            unsafe_allow_html=True,
        )

        # Quick actions
        st.markdown(
            '<p style="font-size: 12px; font-weight: 600; color: #A8B2D1; margin: 20px 0 10px 0;">⚡ QUICK ACTIONS</p>',
            unsafe_allow_html=True,
        )

        col1, col2 = st.columns(2)
        with col1:
            if st.button("📑 Summarize", use_container_width=True):
                summary = get_summary()
                st.session_state.messages.append(
                    {"role": "assistant", "content": summary, "type": "summary"}
                )
                st.rerun()

        with col2:
            if st.button("🔍 Ask AI", use_container_width=True):
                st.session_state.show_question_input = True
                st.rerun()

    st.divider()

    # Settings
    with st.expander("⚙️ Settings", expanded=False):
        st.markdown(
            '<p style="font-size: 12px; color: #A8B2D1; margin: 10px 0;">System Configuration</p>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div style="background: rgba(10, 25, 47, 0.4); border: 1px solid rgba(30, 144, 255, 0.15); 
                        border-radius: 8px; padding: 10px; font-size: 11px; color: #8899BB; line-height: 1.6;">
                <strong style="color: #A8B2D1;">Model Config:</strong><br>
                • Chunks: {CHUNK_SIZE} chars<br>
                • Retrieval: top-{TOP_K_RETRIEVAL}<br>
                • Embeddings: all-MiniLM-L6-v2<br>
                • Mode: Strict RAG
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.success("Chat cleared!")
            st.rerun()

# ============================================================================
# MAIN CONTENT
# ============================================================================

st.markdown(
    '<h1 style="font-size: 36px; margin: 20px 0 8px 0; font-weight: 700; '
    'background: linear-gradient(135deg, #FFFFFF 0%, #A8B2D1 100%); '
    '-webkit-background-clip: text; -webkit-text-fill-color: transparent; '
    'background-clip: text; text-shadow: 0 0 30px rgba(30, 144, 255, 0.1);">PDF AI Assistant</h1>',
    unsafe_allow_html=True,
)

st.markdown(
    '<p style="color: #8899BB; font-size: 15px; margin: 0 0 30px 0; font-weight: 400; letter-spacing: 0.5px;">'
    '✨ Powered by Advanced RAG • Ask anything about your documents</p>',
    unsafe_allow_html=True,
)

# Premium divider with glow effect
st.markdown(
    '<div style="height: 2px; background: linear-gradient(90deg, '
    'transparent 0%, rgba(30, 144, 255, 0.4) 50%, transparent 100%); '
    'margin: 20px 0 30px 0; box-shadow: 0 0 20px rgba(30, 144, 255, 0.3);"></div>',
    unsafe_allow_html=True,
)

# Chat container
chat_container = st.container()

with chat_container:
    # Display messages
    if st.session_state.messages:
        for message in st.session_state.messages:
            if message["role"] == "user":
                st.markdown(
                    f'''<div style="text-align: right; margin: 12px 0;">
                        <div style="display: inline-block; background: rgba(30, 144, 255, 0.15); border-left: 3px solid #1E90FF;
                                    border-radius: 12px; padding: 12px 14px; max-width: 70%; word-wrap: break-word;
                                    color: #FFFFFF; box-shadow: 0 4px 12px rgba(30, 144, 255, 0.08);">
                            {message["content"]}
                        </div>
                    </div>''',
                    unsafe_allow_html=True,
                )

            elif message["role"] == "assistant":
                if message.get("type") == "summary":
                    st.markdown(
                        f'''<div style="margin: 12px 0;">
                            <p style="color: #1E90FF; font-size: 12px; font-weight: 600; margin: 0 0 8px 0;">📑 SUMMARY</p>
                            <div style="background: rgba(10, 25, 47, 0.4); border: 1px solid rgba(30, 144, 255, 0.2);
                                        border-radius: 12px; padding: 12px 14px; color: #A8B2D1; line-height: 1.6;">
                                {message["content"]}
                            </div>
                        </div>''',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'''<div style="margin: 12px 0;">
                            <div style="background: rgba(10, 25, 47, 0.4); border: 1px solid rgba(30, 144, 255, 0.2);
                                        border-radius: 12px; padding: 12px 14px; max-width: 70%; word-wrap: break-word;
                                        color: #A8B2D1; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);">
                                {message["content"]}
                            </div>
                        </div>''',
                        unsafe_allow_html=True,
                    )
    else:
        if not st.session_state.pdf_loaded:
            st.markdown(
                '''<div style="text-align: center; padding: 100px 20px; animation: fade-in-up 0.8s ease;">
                    <p style="font-size: 48px; margin: 0 0 20px 0; animation: float-animation 3s ease-in-out infinite;">📄</p>
                    <h2 style="color: #FFFFFF; font-size: 28px; margin: 0 0 10px 0; text-shadow: 0 0 20px rgba(30, 144, 255, 0.3);">Load a PDF to Get Started</h2>
                    <p style="color: #A8B2D1; font-size: 14px; margin: 0;">Upload a file from the sidebar or load the sample PDF to activate AI assistant</p>
                    
                    <div style="margin-top: 40px; padding: 30px; background: rgba(30, 144, 255, 0.05); border: 1px solid rgba(30, 144, 255, 0.15);
                                border-radius: 16px; backdrop-filter: blur(10px);">
                        <div style="display: flex; align-items: flex-end; justify-content: center; gap: 4px; height: 100px; margin-bottom: 20px;">
                            <div style="width: 3px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.3) 100%);
                                        border-radius: 2px; box-shadow: 0 0 10px rgba(30, 144, 255, 0.4); animation: wave-pulse-1 1.2s ease-in-out infinite;"></div>
                            <div style="width: 3px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.3) 100%);
                                        border-radius: 2px; box-shadow: 0 0 10px rgba(30, 144, 255, 0.4); animation: wave-pulse-2 1.2s ease-in-out infinite 0.1s;"></div>
                            <div style="width: 3px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.3) 100%);
                                        border-radius: 2px; box-shadow: 0 0 10px rgba(30, 144, 255, 0.4); animation: wave-pulse-1 1.2s ease-in-out infinite 0.2s;"></div>
                            <div style="width: 3px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.3) 100%);
                                        border-radius: 2px; box-shadow: 0 0 10px rgba(30, 144, 255, 0.4); animation: wave-pulse-3 1.2s ease-in-out infinite 0.3s;"></div>
                            <div style="width: 3px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.3) 100%);
                                        border-radius: 2px; box-shadow: 0 0 10px rgba(30, 144, 255, 0.4); animation: wave-pulse-2 1.2s ease-in-out infinite 0.4s;"></div>
                            <div style="width: 3px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.3) 100%);
                                        border-radius: 2px; box-shadow: 0 0 10px rgba(30, 144, 255, 0.4); animation: wave-pulse-1 1.2s ease-in-out infinite 0.5s;"></div>
                            <div style="width: 3px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.3) 100%);
                                        border-radius: 2px; box-shadow: 0 0 10px rgba(30, 144, 255, 0.4); animation: wave-pulse-3 1.2s ease-in-out infinite 0.6s;"></div>
                            <div style="width: 3px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.3) 100%);
                                        border-radius: 2px; box-shadow: 0 0 10px rgba(30, 144, 255, 0.4); animation: wave-pulse-2 1.2s ease-in-out infinite 0.7s;"></div>
                            <div style="width: 3px; flex-grow: 1; background: linear-gradient(180deg, #1E90FF 0%, rgba(30, 144, 255, 0.3) 100%);
                                        border-radius: 2px; box-shadow: 0 0 10px rgba(30, 144, 255, 0.4); animation: wave-pulse-1 1.2s ease-in-out infinite 0.8s;"></div>
                        </div>
                        <p style="color: #8899BB; font-size: 12px; margin: 0; font-weight: 500;">AI Assistant Ready • Waiting for PDF</p>
                    </div>
                </div>''',
                unsafe_allow_html=True,
            )

# Input section
st.divider()

if st.session_state.pdf_loaded:
    st.markdown(
        '<p style="font-size: 12px; font-weight: 600; color: #A8B2D1; margin: 0 0 12px 0; text-transform: uppercase; letter-spacing: 1px;">❓ Ask a Question</p>',
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([1, 0.1])

    with col1:
        question = st.text_input(
            "Your question",
            placeholder="e.g., Tell me about the main topics in this PDF...",
            label_visibility="collapsed",
        )

    with col2:
        if st.button("📤", help="Send", use_container_width=True, key="send_btn"):
            if question:
                # Add user message
                st.session_state.messages.append(
                    {"role": "user", "content": question, "type": "question"}
                )

                # Show loading animation
                with st.spinner(""):
                    loading_html = """
                    <div style="text-align: center; padding: 20px;">
                        <div style="display: inline-flex; gap: 6px;">
                            <div style="width: 8px; height: 8px; border-radius: 50%; background: #1E90FF; 
                                        box-shadow: 0 0 10px rgba(30, 144, 255, 0.6);
                                        animation: wave-pulse-1 1s ease-in-out infinite;"></div>
                            <div style="width: 8px; height: 8px; border-radius: 50%; background: #1E90FF; 
                                        box-shadow: 0 0 10px rgba(30, 144, 255, 0.6);
                                        animation: wave-pulse-1 1s ease-in-out infinite 0.1s;"></div>
                            <div style="width: 8px; height: 8px; border-radius: 50%; background: #1E90FF; 
                                        box-shadow: 0 0 10px rgba(30, 144, 255, 0.6);
                                        animation: wave-pulse-1 1s ease-in-out infinite 0.2s;"></div>
                        </div>
                        <p style="color: #A8B2D1; font-size: 12px; margin-top: 8px; font-weight: 500;">Processing question...</p>
                    </div>
                    """
                    st.markdown(loading_html, unsafe_allow_html=True)
                    
                    # Get answer
                    answer = get_answer(question)

                # Add assistant message
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer, "type": "answer"}
                )

                st.rerun()

else:
    st.info("📌 Load a PDF from the sidebar to start asking questions")

# ============================================================================
# FOOTER
# ============================================================================

st.divider()

st.markdown(
    '''<div style="text-align: center; padding: 25px 0; color: #8899BB; font-size: 11px; letter-spacing: 0.5px;">
        <p style="margin: 0 0 8px 0; font-weight: 500;">
            ✨ <span style="color: #1E90FF;">PDF AI Assistant</span> • Powered by Advanced RAG
        </p>
        <p style="margin: 0; color: #667799; font-size: 10px;">
            LangChain • Sentence Transformers • FAISS • Streamlit
        </p>
        <p style="margin: 8px 0 0 0; color: #556688; font-size: 10px; font-weight: 300;">
            © 2025 • Premium AI Document Intelligence Platform
        </p>
    </div>''',
    unsafe_allow_html=True,
)
