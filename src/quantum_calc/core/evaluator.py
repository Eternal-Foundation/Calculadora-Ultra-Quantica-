"""Avaliador seguro de expressões matemáticas (sem ``eval``).

Gramática (descendente recursiva)::

    expressão := termo (('+' | '-') termo)*
    termo     := unário (('*' | '/') unário)*
    unário    := ('+' | '-') unário | potência
    potência  := pósfixo ('^' unário)?        # associativa à direita
    pósfixo   := primário '!'*
    primário  := número | constante | função '(' args ')'
               | '(' expressão ')' | '√' primário

O separador decimal é ``.`` ou ``,``; argumentos são separados por ``;``.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import Enum

MAX_LENGTH = 500
MAX_DEPTH = 50
MAX_FACTORIAL = 170  # 171! não cabe em um float


class AngleMode(Enum):
    DEG = "DEG"
    RAD = "RAD"


class CalculationError(ValueError):
    """Erro com mensagem pronta para o usuário.

    ``position`` é o índice na expressão original, quando conhecido.
    """

    def __init__(self, message: str, position: int | None = None) -> None:
        super().__init__(message)
        self.position = position


@dataclass(frozen=True)
class Token:
    kind: str  # "num", "name", "op" ou "end"
    text: str
    position: int


_TOKEN_RE = re.compile(
    r"(?P<space>\s+)"
    r"|(?P<num>(?:[0-9]+(?:[.,][0-9]*)?|[.,][0-9]+)(?:[eE][+-]?[0-9]+)?)"
    r"|(?P<name>π|τ|[A-Za-z_][A-Za-z_0-9]*)"
    r"|(?P<op>\*\*|[-+*/^!();×÷−√])"
)

_OPERATOR_ALIASES = {"×": "*", "÷": "/", "−": "-", "**": "^"}

CONSTANTS = {"pi": math.pi, "π": math.pi, "tau": math.tau, "τ": math.tau, "e": math.e}


def tokenize(expression: str) -> list[Token]:
    tokens: list[Token] = []
    position = 0
    while position < len(expression):
        match = _TOKEN_RE.match(expression, position)
        if match is None:
            raise CalculationError(
                f"Caractere inválido: '{expression[position]}'", position
            )
        kind = match.lastgroup
        text = match.group()
        if kind != "space":
            if kind == "op":
                text = _OPERATOR_ALIASES.get(text, text)
            tokens.append(Token(kind, text, position))
        position = match.end()
    tokens.append(Token("end", "", len(expression)))
    return tokens


# --- Operações com verificação de domínio ---------------------------------


def _sqrt(x: float) -> float:
    if x < 0:
        raise CalculationError("Raiz quadrada de número negativo")
    return math.sqrt(x)


def _cbrt(x: float) -> float:
    return math.cbrt(x)


def _root(x: float, n: float) -> float:
    if n == 0:
        raise CalculationError("Índice da raiz não pode ser zero")
    if x < 0:
        if not (n.is_integer() and int(n) % 2 == 1):
            raise CalculationError("Raiz de número negativo exige índice ímpar")
        return -_root(-x, n)
    result = _power(x, 1 / n)
    # root(64; 3) deve dar 4, e não 3,9999999999999996.
    nearest = float(round(result))
    return nearest if _power(nearest, n) == x else result


def _power(base: float, exponent: float) -> float:
    if base == 0 and exponent < 0:
        raise CalculationError("Divisão por zero")
    if base < 0 and not exponent.is_integer():
        raise CalculationError("Base negativa com expoente fracionário")
    return math.pow(base, exponent)


def _factorial(x: float) -> float:
    if x < 0 or not x.is_integer():
        raise CalculationError("Fatorial exige inteiro não negativo")
    if x > MAX_FACTORIAL:
        raise CalculationError("Número grande demais")
    return float(math.factorial(int(x)))


def _ln(x: float) -> float:
    if x <= 0:
        raise CalculationError("Logaritmo exige número positivo")
    return math.log(x)


def _log(x: float, base: float = 10.0) -> float:
    if base <= 0 or base == 1:
        raise CalculationError("Base de logaritmo inválida")
    if base == 10:
        _ln(x)
        return math.log10(x)
    return _ln(x) / math.log(base)


def _log2(x: float) -> float:
    _ln(x)
    return math.log2(x)


def _snap(value: float, angle: float) -> float:
    """Zera o ruído de ponto flutuante, como em sin(180°).

    Ângulos muito próximos de zero são preservados.
    """
    return 0.0 if abs(value) < 1e-15 and abs(angle) > 1 else value


def _functions(mode: AngleMode) -> dict[str, tuple[Callable[..., float], int, int]]:
    """Mapa nome -> (função, mínimo de argumentos, máximo de argumentos)."""
    degrees = mode is AngleMode.DEG

    def to_rad(x: float) -> float:
        # A redução em graus evita perda de precisão em ângulos grandes.
        return math.radians(math.fmod(x, 360)) if degrees else x

    def from_rad(x: float) -> float:
        return math.degrees(x) if degrees else x

    def tan(x: float) -> float:
        angle = to_rad(x)
        if abs(math.cos(angle)) < 1e-15:
            raise CalculationError("Tangente indefinida nesse ângulo")
        return _snap(math.tan(angle), angle)

    def inverse(name: str, func: Callable[[float], float]):
        def wrapper(x: float) -> float:
            if not -1 <= x <= 1:
                raise CalculationError(f"{name} exige valor entre -1 e 1")
            return from_rad(func(x))

        return wrapper

    def sin(x: float) -> float:
        angle = to_rad(x)
        return _snap(math.sin(angle), angle)

    def cos(x: float) -> float:
        angle = to_rad(x)
        return _snap(math.cos(angle), angle)

    unary = {
        "sin": sin,
        "cos": cos,
        "tan": tan,
        "asin": inverse("asin", math.asin),
        "acos": inverse("acos", math.acos),
        "atan": lambda x: from_rad(math.atan(x)),
        "sinh": math.sinh,
        "cosh": math.cosh,
        "tanh": math.tanh,
        "sqrt": _sqrt,
        "cbrt": _cbrt,
        "ln": _ln,
        "log2": _log2,
        "exp": math.exp,
        "abs": abs,
    }
    table = {name: (func, 1, 1) for name, func in unary.items()}
    table["log"] = (_log, 1, 2)
    table["root"] = (_root, 2, 2)
    return table


# --- Parser ---------------------------------------------------------------


class _Parser:
    def __init__(
        self, tokens: list[Token], mode: AngleMode, names: Mapping[str, float]
    ) -> None:
        self._tokens = tokens
        self._index = 0
        self._depth = 0
        self._functions = _functions(mode)
        self._names = names

    @property
    def _current(self) -> Token:
        return self._tokens[self._index]

    def _advance(self) -> Token:
        token = self._current
        self._index += 1
        return token

    def _match(self, *operators: str) -> Token | None:
        if self._current.kind == "op" and self._current.text in operators:
            return self._advance()
        return None

    def _expect_close(self) -> None:
        if not self._match(")"):
            raise CalculationError(
                "Parêntese não fechado ou operador ausente", self._current.position
            )

    def parse(self) -> float:
        value = self._expression()
        token = self._current
        if token.kind != "end":
            if token.text == ")":
                message = "Parêntese fechado sem abertura"
            elif token.text == ";":
                message = "';' só separa argumentos de função"
            else:
                message = "Falta um operador (use * para multiplicar)"
            raise CalculationError(message, token.position)
        return value

    def _expression(self) -> float:
        value = self._term()
        while operator := self._match("+", "-"):
            right = self._term()
            value = value + right if operator.text == "+" else value - right
        return value

    def _term(self) -> float:
        value = self._unary()
        while operator := self._match("*", "/"):
            right = self._unary()
            if operator.text == "*":
                value *= right
            elif right == 0:
                raise CalculationError("Divisão por zero", operator.position)
            else:
                value /= right
        return value

    def _unary(self) -> float:
        # Todo caminho recursivo passa por aqui: um único limite basta.
        self._depth += 1
        if self._depth > MAX_DEPTH:
            raise CalculationError("Expressão aninhada demais")
        if operator := self._match("+", "-"):
            value = self._unary()
            if operator.text == "-":
                value = -value
        else:
            value = self._power_expr()
        self._depth -= 1
        return value

    def _power_expr(self) -> float:
        value = self._postfix()
        if self._match("^"):
            value = _power(value, self._unary())
        return value

    def _postfix(self) -> float:
        value = self._primary()
        while self._match("!"):
            value = _factorial(value)
        return value

    def _primary(self) -> float:
        token = self._advance()
        if token.kind == "num":
            return float(token.text.replace(",", "."))
        if token.kind == "name":
            return self._name(token)
        if token.text == "(":
            value = self._expression()
            self._expect_close()
            return value
        if token.text == "√":
            self._depth += 1
            if self._depth > MAX_DEPTH:
                raise CalculationError("Expressão aninhada demais")
            value = _sqrt(self._primary())
            self._depth -= 1
            return value
        if token.kind == "end":
            raise CalculationError("Expressão incompleta", token.position)
        raise CalculationError(f"'{token.text}' inesperado", token.position)

    def _name(self, token: Token) -> float:
        if token.text in self._names:
            return self._names[token.text]
        if token.text not in self._functions:
            raise CalculationError(f"Nome desconhecido: {token.text}", token.position)

        func, minimum, maximum = self._functions[token.text]
        if not self._match("("):
            raise CalculationError(
                f"Use parênteses: {token.text}(...)", self._current.position
            )
        arguments = [self._expression()]
        while self._match(";"):
            arguments.append(self._expression())
        self._expect_close()
        if not minimum <= len(arguments) <= maximum:
            raise CalculationError(
                f"Número de argumentos inválido em {token.text}", token.position
            )
        return func(*arguments)


def evaluate(
    expression: str,
    angle_mode: AngleMode = AngleMode.RAD,
    variables: Mapping[str, float] | None = None,
) -> float:
    """Avalia ``expression`` e devolve um ``float`` finito.

    ``variables`` permite, no futuro, avaliar f(x) no módulo de gráficos.
    Qualquer falha é reportada como :class:`CalculationError`.
    """
    if not expression.strip():
        raise CalculationError("Digite uma expressão")
    if len(expression) > MAX_LENGTH:
        raise CalculationError("Expressão longa demais")

    names = {**CONSTANTS, **(variables or {})}
    try:
        value = _Parser(tokenize(expression), angle_mode, names).parse()
    except OverflowError:
        raise CalculationError("Número grande demais") from None

    if math.isnan(value):
        raise CalculationError("Resultado indefinido")
    if math.isinf(value):
        raise CalculationError("Número grande demais")
    return value


def format_result(value: float) -> str:
    """Formata com 15 dígitos significativos e vírgula decimal."""
    if value == 0:
        return "0"
    return format(value, ".15g").replace(".", ",")
