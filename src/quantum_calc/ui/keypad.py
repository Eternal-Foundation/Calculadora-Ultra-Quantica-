"""Teclado científico."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QGridLayout, QPushButton, QSizePolicy, QWidget

# (rótulo, texto inserido ou ação, papel visual)
KEYS = (
    (("sin", "sin(", "func"), ("cos", "cos(", "func"), ("tan", "tan(", "func"),
     ("ln", "ln(", "func"), ("log", "log(", "func")),
    (("asin", "asin(", "func"), ("acos", "acos(", "func"), ("atan", "atan(", "func"),
     ("eˣ", "exp(", "func"), ("|x|", "abs(", "func")),
    (("√", "sqrt(", "func"), ("ⁿ√", "root(", "func"), ("xʸ", "^", "func"),
     ("x²", "^2", "func"), ("n!", "!", "func")),
    (("π", "π", "func"), ("e", "e", "func"), ("(", "(", "func"),
     (")", ")", "func"), (";", ";", "func")),
    (("7", "7", "digit"), ("8", "8", "digit"), ("9", "9", "digit"),
     ("⌫", "@backspace", "clear"), ("C", "@clear", "clear")),
    (("4", "4", "digit"), ("5", "5", "digit"), ("6", "6", "digit"),
     ("×", "×", "operator"), ("÷", "÷", "operator")),
    (("1", "1", "digit"), ("2", "2", "digit"), ("3", "3", "digit"),
     ("+", "+", "operator"), ("−", "−", "operator")),
    (("0", "0", "digit"), (",", ",", "digit"), ("=", "@equals", "equals")),
)

COLUMNS = 5



class Keypad(QWidget):
    pressed = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        grid = QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(6)
        self.buttons: dict[str, QPushButton] = {}

        for row, keys in enumerate(KEYS):
            column = 0
            for label, value, role in keys:
                button = QPushButton(label)
                button.setProperty("role", role)
                button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                # Mantém o foco (e o cursor) no visor.
                button.setFocusPolicy(Qt.NoFocus)
                button.clicked.connect(
                    lambda _checked=False, v=value: self.pressed.emit(v)
                )
                # O "=" ocupa o resto da última linha.
                span = COLUMNS - column if value == "@equals" else 1
                grid.addWidget(button, row, column, 1, span)
                self.buttons[label] = button
                column += span
