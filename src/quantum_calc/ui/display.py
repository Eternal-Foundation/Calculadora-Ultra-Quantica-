"""Campo de expressão."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QInputMethodEvent, QKeyEvent
from PySide6.QtWidgets import QLineEdit


class ExpressionEdit(QLineEdit):
    """QLineEdit que trata Enter, Esc e a digitação logo após um resultado."""

    submitted = Signal()
    cleared = Signal()
    typed_after_result = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.after_result = False

    def keyPressEvent(self, event: QKeyEvent) -> None:
        key, text = event.key(), event.text()
        if key in (Qt.Key_Return, Qt.Key_Enter) or text == "=":
            self.submitted.emit()
        elif key == Qt.Key_Escape:
            self.cleared.emit()
        elif (
            self.after_result
            and text
            and text.isprintable()
            and not event.modifiers() & (Qt.ControlModifier | Qt.MetaModifier)
        ):
            self.typed_after_result.emit(text)
        else:
            super().keyPressEvent(event)

    def inputMethodEvent(self, event: QInputMethodEvent) -> None:
        # Teclas mortas (o "^" do ABNT2) chegam por aqui.
        if self.after_result and event.commitString():
            self.typed_after_result.emit(event.commitString())
        else:
            super().inputMethodEvent(event)
