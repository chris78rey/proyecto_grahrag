"""Enforcement del contrato arquitectónico (ADR-0005).

Lee architecture/contract.yaml y verifica que cada componente obligatorio tenga
su módulo de código esperado. Exit 0 = cumplido, Exit 1 = componente faltante.

Uso:
    uv run python tools/check_contract.py
"""
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTRACT = ROOT / "architecture" / "contract.yaml"


def load_contract() -> dict[str, Any]:
    with CONTRACT.open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    if not isinstance(data, dict):
        raise SystemExit("contract.yaml inválido: raíz no es objeto")
    return data


def check_gate_codigo(data: dict[str, Any]) -> list[str]:
    """gate-codigo: modulo_esperado de cada componente obligatorio debe existir."""
    missing: list[str] = []
    for comp in data.get("components", []):
        if not comp.get("obligatorio"):
            continue
        module = comp.get("modulo_esperado")
        if not module:
            missing.append(f"{comp['id']}: sin modulo_esperado")
            continue
        path = ROOT / module
        if not path.exists():
            missing.append(f"{comp['id']}: falta módulo {module}")
    return missing


def main() -> int:
    data = load_contract()
    if data.get("enforcement") != "strict":
        print("FALLO: enforcement no es 'strict'")
        return 1

    missing = check_gate_codigo(data)
    if missing:
        print("CONTRATO INCUMPLIDO — componentes obligatorios sin código:")
        for item in missing:
            print(f"  - {item}")
        return 1

    total = len(data.get("components", []))
    gates = len(data.get("gates", []))
    print(f"CONTRATO OK: {total} componentes, {gates} gates, enforcement strict")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
