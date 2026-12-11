"""Ponto de entrada: ``python -m quantum_calc``."""

import sys


def main() -> int:
    try:
        from quantum_calc.ui.app import run
    except ImportError as exc:
        print(f"Não foi possível carregar a interface: {exc}", file=sys.stderr)
        print("Ative o ambiente virtual e rode: pip install -e .", file=sys.stderr)
        return 1
    return run(sys.argv)


if __name__ == "__main__":
    raise SystemExit(main())
