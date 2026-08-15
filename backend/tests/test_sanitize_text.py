"""Tests del saneado de texto (bytes NUL/control que PostgreSQL rechaza)."""
from app.ingestion.text_extractor import sanitize_text


def test_sanitize_removes_nul_and_control() -> None:
    assert sanitize_text("hola\x00mundo\x07") == "holamundo"


def test_sanitize_keeps_newlines_and_tabs() -> None:
    assert sanitize_text("a\nb\tc\rd") == "a\nb\tc\rd"


def test_sanitize_keeps_accents_and_emoji() -> None:
    assert sanitize_text("café ☕ ñandú") == "café ☕ ñandú"


def test_sanitize_removes_postgresql_invalid_characters() -> None:
    text = "Inicio\x00contenido\x01válido\nsegunda línea\tfinal"
    cleaned = sanitize_text(text)

    assert "\x00" not in cleaned
    assert "\x01" not in cleaned
    assert "\n" in cleaned
    assert "\t" in cleaned
    assert cleaned == "Iniciocontenidoválido\nsegunda línea\tfinal"
