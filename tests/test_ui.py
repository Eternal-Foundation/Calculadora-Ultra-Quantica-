"""Teste de fumaça da interface. É pulado se o PySide6 não estiver instalado."""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from quantum_calc.ui.app import load_theme  # noqa: E402
from quantum_calc.ui.main_window import MainWindow  # noqa: E402


@pytest.fixture(scope="module")
def app():
    instance = QApplication.instance() or QApplication([])
    instance.setStyleSheet(load_theme())
    return instance


@pytest.fixture
def window(app):
    widget = MainWindow()
    widget.show()
    yield widget
    widget.close()


def test_buttons(window):
    for label in ("7", "×", "6", "="):
        window.keypad.buttons[label].click()
    assert window.display.text() == "42"


def test_keyboard(window):
    QTest.keyClicks(window.display, "2^5")
    QTest.keyClick(window.display, Qt.Key_Return)
    assert window.display.text() == "32"
    QTest.keyClicks(window.display, "+1")
    QTest.keyClick(window.display, Qt.Key_Return)
    assert window.display.text() == "33"
    QTest.keyClick(window.display, Qt.Key_Escape)
    assert window.display.text() == ""


def test_error_message(window):
    QTest.keyClicks(window.display, "1/0")
    QTest.keyClick(window.display, Qt.Key_Return)
    assert window.message.text() == "Divisão por zero"
