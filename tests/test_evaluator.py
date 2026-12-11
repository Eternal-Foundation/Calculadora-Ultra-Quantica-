import math

import pytest

from quantum_calc.core.evaluator import (
    AngleMode,
    CalculationError,
    evaluate,
    format_result,
)


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("1+2*3", 7),
        ("(1+2)*3", 9),
        ("10/4", 2.5),
        ("8−3×2÷6", 7),
        ("2^3^2", 512),
        ("2**10", 1024),
        ("-2^2", -4),
        ("(-2)^2", 4),
        ("2^-1", 0.5),
        ("--3", 3),
        ("5!", 120),
        ("0!", 1),
        ("-3!", -6),
        ("1,5+2.5", 4),
        (".5*4", 2),
        ("1e3+1", 1001),
        ("sqrt(16)", 4),
        ("√9+1", 4),
        ("√(2+2)", 2),
        ("cbrt(-27)", -3),
        ("root(32;5)", 2),
        ("root(-8;3)", -2),
        ("root(64;3)!", 24),
        ("ln(e)", 1),
        ("log(1000)", 3),
        ("log(8;2)", 3),
        ("log2(32)", 5),
        ("exp(0)", 1),
        ("abs(-4)", 4),
        ("2*pi", math.tau),
        ("τ-2*π", 0),
        ("sinh(0)+cosh(0)+tanh(0)", 1),
        ("sqrt(abs(-3)^2+4^2)", 5),
    ],
)
def test_valid_expressions(expression, expected):
    assert evaluate(expression) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("sin(30)", 0.5),
        ("cos(60)", 0.5),
        ("tan(45)", 1),
        ("sin(180)", 0),
        ("cos(90)", 0),
        ("asin(1)", 90),
        ("acos(0)", 90),
        ("atan(1)", 45),
        ("sin(360000030)", 0.5),
    ],
)
def test_degrees(expression, expected):
    assert evaluate(expression, AngleMode.DEG) == pytest.approx(expected)


def test_radians():
    assert evaluate("sin(pi/2)") == pytest.approx(1)
    assert evaluate("sin(pi)") == 0


@pytest.mark.parametrize(
    ("expression", "fragment"),
    [
        ("", "Digite"),
        ("1/0", "Divisão por zero"),
        ("0^-1", "Divisão por zero"),
        ("1/(2-2)", "Divisão por zero"),
        ("(1+2", "Parêntese não fechado"),
        ("1+2)", "sem abertura"),
        ("()", "inesperado"),
        ("1+", "incompleta"),
        ("*3", "inesperado"),
        ("2π", "Falta um operador"),
        ("1;2", "separa argumentos"),
        ("1.2.3", "Falta um operador"),
        ("sqrt(-1)", "negativo"),
        ("ln(0)", "positivo"),
        ("log(-5)", "positivo"),
        ("log(5;1)", "Base"),
        ("asin(2)", "entre -1 e 1"),
        ("(-8)^(1/3)", "fracionário"),
        ("root(-4;2)", "ímpar"),
        ("root(4;0)", "zero"),
        ("(-1)!", "inteiro"),
        ("2,5!", "inteiro"),
        ("171!", "grande"),
        ("9^9^9", "grande"),
        ("exp(1000)", "grande"),
        ("1e308*10", "grande"),
        ("1e999-1e999", "indefinido"),
        ("sin 30", "parênteses"),
        ("sin(1;2)", "argumentos"),
        ("abc+1", "desconhecido"),
        ("2$3", "Caractere inválido"),
    ],
)
def test_errors(expression, fragment):
    with pytest.raises(CalculationError, match=fragment):
        evaluate(expression)


def test_tiny_angle_is_not_zeroed():
    assert evaluate("sin(1e-20)") == 1e-20


def test_tangent_singularity():
    with pytest.raises(CalculationError, match="indefinida"):
        evaluate("tan(90)", AngleMode.DEG)


@pytest.mark.parametrize(
    "expression",
    [
        "__import__('os').system('id')",
        "(1).__class__",
        "open('x')",
        "lambda: 1",
        "[1,2]",
    ],
)
def test_python_code_is_rejected(expression):
    with pytest.raises(CalculationError):
        evaluate(expression)


@pytest.mark.parametrize(
    "expression",
    ["(" * 200 + "1" + ")" * 200, "-" * 400 + "1", "√" * 400 + "1", "1+" * 400 + "1"],
)
def test_hostile_sizes_do_not_crash(expression):
    with pytest.raises(CalculationError):
        evaluate(expression)


def test_error_position():
    with pytest.raises(CalculationError) as info:
        evaluate("12+$")
    assert info.value.position == 3


def test_variables():
    assert evaluate("x^2+1", variables={"x": 3}) == 10


@pytest.mark.parametrize(
    ("value", "text"),
    [(0.1 + 0.2, "0,3"), (4.0, "4"), (-0.0, "0"), (1e20, "1e+20")],
)
def test_format_result(value, text):
    assert format_result(value) == text
    assert evaluate(text) == pytest.approx(value)
