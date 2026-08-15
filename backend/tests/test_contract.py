"""Tests del enforcement del contrato (ADR-0005)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from check_contract import check_gate_codigo, load_contract  # noqa: E402


def test_contract_has_10_components() -> None:
    data = load_contract()
    assert len(data["components"]) == 10


def test_contract_is_strict() -> None:
    assert load_contract()["enforcement"] == "strict"


def test_contract_has_3_gates() -> None:
    assert len(load_contract()["gates"]) == 3


def test_all_obligatory_modules_exist(tmp_path: Path) -> None:
    """gate-codigo: los 10 módulos obligatorios deben existir en el repo real."""
    data = load_contract()
    missing = check_gate_codigo(data)
    assert missing == [], f"Componentes sin módulo: {missing}"
