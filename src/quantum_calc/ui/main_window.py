"""Janela principal: liga os widgets ao :class:`CalculatorState`."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from quantum_calc.ui.display import ExpressionEdit
from quantum_calc.ui.keypad import Keypad
from quantum_calc.ui.state import CalculatorState


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Calculadora Ultra Quântica 5000")
        self.state = CalculatorState()

        title = QLabel("ULTRA QUÂNTICA 5000")
        title.setObjectName("title")

        self.angle_button = QPushButton()
        self.angle_button.setObjectName("angle")
        self.angle_button.setFocusPolicy(Qt.NoFocus)
        self.angle_button.setToolTip("Alternar entre graus e radianos")
        self.angle_button.clicked.connect(self._toggle_angle)

        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setTextFormat(Qt.PlainText)
        self.message.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.message.setWordWrap(True)

        self.display = ExpressionEdit()
        self.display.setObjectName("display")
        self.display.setAlignment(Qt.AlignRight)
        self.display.setPlaceholderText("0")
        self.display.textEdited.connect(self._edited)
        self.display.submitted.connect(lambda: self._handle("@equals"))
        self.display.cleared.connect(lambda: self._handle("@clear"))
        self.display.typed_after_result.connect(self._handle)

        self.keypad = Keypad()
        self.keypad.pressed.connect(self._handle)

        header = QHBoxLayout()
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.angle_button)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addLayout(header)
        layout.addWidget(self.message)
        layout.addWidget(self.display)
        layout.addWidget(self.keypad, stretch=1)
        self.setCentralWidget(central)

        self._refresh()
        self.display.setFocus()

    def _edited(self, text: str) -> None:
        self.state.sync(text, self.display.cursorPosition())
        self._refresh(update_text=False)

    def _handle(self, value: str) -> None:
        self.state.sync(self.display.text(), self.display.cursorPosition())
        if self.display.hasSelectedText() and value != "@equals":
            # Digitar ou apagar substitui a seleção.
            start = self.display.selectionStart()
            end = start + len(self.display.selectedText())
            text = self.state.text
            self.state.sync(text[:start] + text[end:], start)
            if value == "@backspace":
                self._refresh()
                return

        if value == "@equals":
            self.state.calculate()
        elif value == "@clear":
            self.state.clear()
        elif value == "@backspace":
            self.state.backspace()
        else:
            self.state.insert(value)
        self._refresh()

    def _toggle_angle(self) -> None:
        self.state.toggle_angle_mode()
        self._refresh()

    def _refresh(self, update_text: bool = True) -> None:
        if update_text:
            self.display.setText(self.state.text)
            self.display.setCursorPosition(self.state.cursor)
        self.display.after_result = self.state.just_evaluated
        self.angle_button.setText(self.state.angle_mode.value)
        self.message.setText(self.state.message)
        self.message.setProperty("error", self.state.is_error)
        # Reaplica o QSS que depende da propriedade "error".
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
