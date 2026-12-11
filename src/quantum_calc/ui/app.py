"""Criação da QApplication e carregamento do tema."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QApplication

from quantum_calc.ui.main_window import MainWindow

THEME_PATH = Path(__file__).with_name("theme.qss")


def load_theme() -> str:
    return THEME_PATH.read_text(encoding="utf-8")


def run(argv: list[str]) -> int:
    app = QApplication(argv)
    app.setApplicationName("quantum-calc")
    # Liga a janela ao ícone do .desktop no Wayland e no X11.
    app.setDesktopFileName("io.github.quantumcalc.Calculadora")
    app.setStyle("Fusion")  # base igual em Linux e Windows
    app.setStyleSheet(load_theme())
    window = MainWindow()
    window.resize(window.sizeHint())
    window.show()
    return app.exec()
