# app.py
# Project 100 — LLM-SlideGen | Step 9
# Streamlit UI — wires document_loader → chain_builder → pptx_generator
# Theme: Midnight Green #0D2818 | Zero hardcoding | All config from secrets.toml

import os
import io
import streamlit as st
from pathlib import Path
from document_loader import load_uploaded_file, load_document
from chain_builder import load_secrets, build_chain, generate_slide_data
from pptx_generator import generate_pptx


# ── Page Config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="LLM-SlideGen",
    page_icon="🟢",
    layout="centered",
    initial_sidebar_state="collapsed",
)


# ── Theme Injection ───────────────────────────────────────────────────────────

st.markdown("""
<style>
    /* ── Base ── */
    html, body, [data-testid="stAppViewContainer"] {
        background-color: #0D2818;
        color: #E8F5E9;
        font-family: 'Segoe UI', sans-serif;
    }

    /* ── Main block ── */
    [data-testid="block-container"] {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* ── Header ── */
    .slg-header {
        text-align: center;
        padding: 2rem 0 1rem 0;
    }
    .slg-header h1 {
        font-size: 2.4rem;
        font-weight: 800;
        color: #A8D5A2;
        letter-spacing: -0.5px;
        margin-bottom: 0.2rem;
    }
    .slg-header p {
        font-size: 1rem;
        color: #6DBF67;
        margin: 0;
    }

    /* ── Divider ── */
    .slg-divider {
        border: none;
        border-top: 1px solid #1B4332;
        margin: 1.5rem 0;
    }

    /* ── Section label ── */
    .slg-label {
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        color: #6DBF67;
        margin-bottom: 0.4rem;
    }

    /* ── Input fields ── */
    input, textarea, [data-testid="stTextInput"] input {
        background-color: #0F3622 !important;
        color: #E8F5E9 !important;
        border: 1px solid #1B4332 !important;
        border-radius: 6px !important;
    }

    /* ── File uploader ── */
    [data-testid="stFileUploader"] {
        background-color: #0F3622;
        border: 1px dashed #2D6A4F;
        border-radius: 8px;
        padding: 1rem;
    }

    /* ── Buttons ── */
    .stButton > button {
        background-color: #2D6A4F;
        color: #E8F5E9;
        border: none;
        border-radius: 6px;
        padding: 0.6rem 1.8rem;
        font-weight: 600;
        font-size: 0.95rem;
        width: 100%;
        transition: background-color 0.2s ease;
    }
    .stButton > button:hover {
        background-color: #40916C;
        color: #ffffff;
    }

    /* ── Download button ── */
    [data-testid="stDownloadButton"] > button {
        background-color: #40916C;
        color: #ffffff;
        border: none;
        border-radius: 6px;
        padding: 0.6rem 1.8rem;
        font-weight: 700;
        font-size: 1rem;
        width: 100%;
    }
    [data-testid="stDownloadButton"] > button:hover {
        background-color: #52B788;
    }

    /* ── Radio buttons ── */
    [data-testid="stRadio"] label {
        color: #A8D5A2 !important;
        font-size: 0.9rem;
    }

    /* ── Status / info boxes ── */
    [data-testid="stAlert"] {
        background-color: #0F3622;
        border-left: 3px solid #40916C;
        color: #A8D5A2;
        border-radius: 6px;
    }

    /* ── Spinner ── */
    [data-testid="stSpinner"] {
        color: #6DBF67;
    }

    /* ── Footer ── */
    .slg-footer {
        text-align: center;
        font-size: 0.75rem;
        color: #2D6A4F;
        padding-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)


# ── Header ────────────────────────────────────────────────────────────────────

st.markdown("""
<div class="slg-header">
    <h1>🟢 LLM-SlideGen</h1>
    <p>AI-powered slide deck generator — upload a document or enter a topic</p>
</div>
<hr class="slg-divider">
""", unsafe_allow_html=True)


# ── Input Mode ────────────────────────────────────────────────────────────────

st.markdown('<div class="slg-label">Input Mode</div>', unsafe_allow_html=True)
input_mode = st.radio(
    label="input_mode",
    options=["📄 Upload Document", "✏️ Enter Topic"],
    horizontal=True,
    label_visibility="collapsed",
)

st.markdown('<hr class="slg-divider">', unsafe_allow_html=True)


# ── Input Section ─────────────────────────────────────────────────────────────

chunks      = []
topic_input = ""

if input_mode == "📄 Upload Document":
    st.markdown('<div class="slg-label">Upload your file</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        label="upload",
        type=["pdf", "docx", "txt"],
        label_visibility="collapsed",
    )

    if uploaded_file:
        with st.spinner("Reading and chunking document..."):
            try:
                chunks = load_uploaded_file(uploaded_file)
                st.success(f"✅ Document loaded — {len(chunks)} chunk(s) extracted.")
            except Exception as e:
                st.error(f"❌ Failed to load document: {e}")

else:
    st.markdown('<div class="slg-label">Enter your topic</div>', unsafe_allow_html=True)
    topic_input = st.text_input(
        label="topic",
        placeholder="e.g. Machine Learning in Healthcare",
        label_visibility="collapsed",
    )


# ── Slide Count ───────────────────────────────────────────────────────────────

st.markdown('<hr class="slg-divider">', unsafe_allow_html=True)
st.markdown('<div class="slg-label">Number of Slides</div>', unsafe_allow_html=True)
slide_count = st.slider(
    label="slides",
    min_value=3,
    max_value=15,
    value=6,
    label_visibility="collapsed",
)


# ── Generate ──────────────────────────────────────────────────────────────────

st.markdown('<hr class="slg-divider">', unsafe_allow_html=True)

if st.button("⚡ Generate Slides"):

    # ── Validate input ──
    if input_mode == "📄 Upload Document" and not chunks:
        st.warning("⚠️ Please upload a document first.")
        st.stop()

    if input_mode == "✏️ Enter Topic" and not topic_input.strip():
        st.warning("⚠️ Please enter a topic.")
        st.stop()

    # ── Build prompt context ──
    if input_mode == "📄 Upload Document":
        context = "\n\n".join(chunks[:6])  # Feed first 6 chunks to stay within token limit
        prompt  = f"Generate {slide_count} slides based on the following document content:\n\n{context}"
    else:
        prompt = f"Generate {slide_count} slides about: {topic_input.strip()}"

    # ── Run LLM chain ──
    with st.spinner("🤖 AI is generating your slides..."):
        try:
            secrets    = load_secrets()
            chain      = build_chain(secrets)
            slide_json = generate_slide_data(prompt, slide_count, 4, secrets)
        except Exception as e:
            st.error(f"❌ LLM error: {e}")
            st.stop()

    # ── Generate PPTX ──
    with st.spinner("🎨 Building your presentation..."):
        try:
            pptx_bytes = generate_pptx(slide_json)
        except Exception as e:
            st.error(f"❌ PPTX generation error: {e}")
            st.stop()

    # ── Success ──
    st.success("✅ Slides generated successfully!")

    # ── Download ──
    st.markdown('<hr class="slg-divider">', unsafe_allow_html=True)
    st.markdown('<div class="slg-label">Download</div>', unsafe_allow_html=True)

    filename = (
        f"{topic_input.strip()[:30].replace(' ', '_')}.pptx"
        if input_mode == "✏️ Enter Topic"
        else f"{Path(uploaded_file.name).stem}_slides.pptx"
    )

    st.download_button(
        label="⬇️ Download Presentation",
        data=pptx_bytes,
        file_name=filename,
        mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
    )


# ── Footer ────────────────────────────────────────────────────────────────────

st.markdown("""
<hr class="slg-divider">
<div class="slg-footer">LLM-SlideGen · Powered by Cerebras + LangChain · Midnight Green Theme</div>
""", unsafe_allow_html=True)