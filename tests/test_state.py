from quantum_calc.ui.state import CalculatorState


def typed(*pieces: str) -> CalculatorState:
    state = CalculatorState()
    for piece in pieces:
        state.insert(piece)
    return state


def test_calculate_shows_result_and_expression():
    state = typed("2", "+", "2")
    state.calculate()
    assert (state.text, state.message) == ("4", "2+2 =")


def test_operator_reuses_result():
    state = typed("2", "+", "2")
    state.calculate()
    state.insert("×")
    state.insert("3")
    state.calculate()
    assert state.text == "12"


def test_digit_after_result_starts_over():
    state = typed("2", "+", "2")
    state.calculate()
    state.insert("7")
    assert state.text == "7"


def test_negative_result_is_parenthesised():
    state = typed("0", "−", "2")
    state.calculate()
    state.insert("^2")
    state.calculate()
    assert state.text == "4"


def test_error_keeps_expression_and_moves_cursor():
    state = typed("1", "+", "$")
    state.calculate()
    assert state.is_error
    assert (state.text, state.cursor) == ("1+$", 2)


def test_insert_at_cursor_and_backspace():
    state = typed("1", "3")
    state.sync("13", 1)
    state.insert("2")
    assert state.text == "123"
    state.backspace()
    assert (state.text, state.cursor) == ("13", 1)


def test_default_is_degrees_and_toggles():
    state = typed("sin(", "9", "0", ")")
    state.calculate()
    assert state.text == "1"
    state.toggle_angle_mode()
    assert state.angle_mode.value == "RAD"
