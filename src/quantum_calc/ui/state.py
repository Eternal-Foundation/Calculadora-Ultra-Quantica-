"""Estado do visor, sem Qt, para poder ser testado isoladamente."""

from __future__ import annotations

from quantum_calc.core.evaluator import (
    AngleMode,
    CalculationError,
    evaluate,
    format_result,
)

_CONTINUATIONS = ("+", "-", "−", "*", "×", "/", "÷", "^", "!")


class CalculatorState:
    """Texto, cursor e mensagem exibidos pela calculadora."""

    def __init__(self) -> None:
        self.angle_mode = AngleMode.DEG
        self.clear()

    def clear(self) -> None:
        self.text = ""
        self.cursor = 0
        self.message = ""
        self.is_error = False
        self.just_evaluated = False

    def sync(self, text: str, cursor: int) -> None:
        """Recebe o que o usuário editou direto no visor."""
        if text != self.text:
            self.message = ""
            self.is_error = False
            self.just_evaluated = False
        self.text, self.cursor = text, cursor

    def insert(self, piece: str) -> None:
        if self.just_evaluated:
            if piece.startswith(_CONTINUATIONS):
                # (-2)^2 deve dar 4, e não -(2^2).
                if self.text.startswith("-"):
                    self.text = f"({self.text})"
                self.cursor = len(self.text)
            else:
                self.text, self.cursor = "", 0
        self.message = ""
        self.is_error = False
        self.just_evaluated = False
        self.text = self.text[: self.cursor] + piece + self.text[self.cursor :]
        self.cursor += len(piece)

    def backspace(self) -> None:
        self.just_evaluated = False
        self.message = ""
        self.is_error = False
        if self.cursor:
            self.text = self.text[: self.cursor - 1] + self.text[self.cursor :]
            self.cursor -= 1

    def calculate(self) -> None:
        if self.just_evaluated:
            return
        try:
            result = format_result(evaluate(self.text, self.angle_mode))
        except CalculationError as exc:
            self.message = str(exc)
            self.is_error = True
            if exc.position is not None:
                self.cursor = exc.position
            return
        self.message = f"{self.text} ="
        self.text, self.cursor = result, len(result)
        self.is_error = False
        self.just_evaluated = True

    def toggle_angle_mode(self) -> None:
        self.angle_mode = (
            AngleMode.RAD if self.angle_mode is AngleMode.DEG else AngleMode.DEG
        )
