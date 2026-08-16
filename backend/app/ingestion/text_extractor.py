"""Extracción de texto plano desde PDF, DOCX, TXT y Markdown (ADR fuentes iniciales)."""
import unicodedata
from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader


class UnsupportedFormatError(ValueError):
    pass


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}

# PostgreSQL rechaza bytes NUL y algunos caracteres de control en campos TEXT.
_SAFE_CONTROL = {"\n", "\t", "\r"}


def sanitize_text(text: str) -> str:
    """Elimina bytes NUL y caracteres de control no imprimibles que PostgreSQL rechaza."""
    chars = []
    for ch in text:
        if ch == "\x00" or ch in "\uffff\ufffe":
            continue
        if unicodedata.category(ch) == "Cc" and ch not in _SAFE_CONTROL:
            continue
        chars.append(ch)
    return "".join(chars)


def extract_text(path: Path) -> str:
    return "\n".join(text for _page_number, text in extract_pages(path))


def extract_pages(path: Path) -> list[tuple[int | None, str]]:
    """Extrae texto conservando el número de página cuando el formato lo permite."""
    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise UnsupportedFormatError(f"Formato no soportado: {ext}")
    if ext == ".pdf":
        return [(i + 1, sanitize_text(page)) for i, page in enumerate(_extract_pdf_pages(path))]
    if ext == ".docx":
        return [(None, sanitize_text(_extract_docx(path)))]
    return [(None, sanitize_text(path.read_text(encoding="utf-8", errors="replace")))]


def _extract_pdf(path: Path) -> str:
    return "\n".join(_extract_pdf_pages(path))


def _extract_pdf_pages(path: Path) -> list[str]:
    reader = PdfReader(str(path))
    return [page.extract_text() or "" for page in reader.pages]


def _extract_docx(path: Path) -> str:
    doc = DocxDocument(str(path))
    return "\n".join(p.text for p in doc.paragraphs if p.text)
