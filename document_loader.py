# document_loader.py
# Project 100 — LLM-SlideGen | Step 8
# Loads PDF / DOCX / TXT → cleans → chunks via LangChain splitter
# All config from secrets.toml — zero hardcoding

import os
import streamlit as st
from pathlib import Path
from pypdf import PdfReader
import docx2txt
from langchain_text_splitters import RecursiveCharacterTextSplitter


def _cfg(key: str, default=None) -> str:
    try:
        return st.secrets[key]
    except Exception:
        return os.environ.get(key, default)


CHUNK_SIZE    = int(_cfg("CHUNK_SIZE",    "1500"))
CHUNK_OVERLAP = int(_cfg("CHUNK_OVERLAP", "200"))

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def _extract_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


def _extract_docx(path: Path) -> str:
    return docx2txt.process(str(path))


def _extract_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


_EXTRACTOR_MAP = {
    ".pdf":  _extract_pdf,
    ".docx": _extract_docx,
    ".txt":  _extract_txt,
}


def load_document(file_path: str) -> list[str]:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Document not found: {path}")

    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{ext}'. Supported: {SUPPORTED_EXTENSIONS}"
        )

    extractor = _EXTRACTOR_MAP[ext]
    raw_text  = extractor(path)
    clean     = _clean_text(raw_text)

    if not clean.strip():
        raise ValueError(f"No extractable text found in: {path.name}")

    return _chunk_text(clean)


def load_uploaded_file(uploaded_file) -> list[str]:
    import tempfile

    suffix = Path(uploaded_file.name).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{suffix}'. Supported: {SUPPORTED_EXTENSIONS}"
        )

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    try:
        chunks = load_document(tmp_path)
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    return chunks


def _clean_text(text: str) -> str:
    text = text.replace("\x00", "")
    lines = [line.rstrip() for line in text.splitlines()]
    cleaned, blank_run = [], 0
    for line in lines:
        if line == "":
            blank_run += 1
            if blank_run <= 2:
                cleaned.append(line)
        else:
            blank_run = 0
            cleaned.append(line)
    return "\n".join(cleaned)


def _chunk_text(text: str) -> list[str]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_text(text)