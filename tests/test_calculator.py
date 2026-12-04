import pytest

from app.services.calculator import calculate


@pytest.mark.parametrize("expression,answer", [
    ("۲۴ × ۳", "72"), ("(12 + 8) / 4", "5"),
    ("1/2 + 1/3", "5/6"), ("۰٫۱ + ۰٫۲", "3/10"),
    ("250 * 20 / 100", "50"), ("-3 + 2", "-1"),
])
def test_exact_arithmetic(expression, answer):
    assert calculate(expression) == answer


@pytest.mark.parametrize("expression", [
    "1/0", "2**100000", "__import__('os')", "x + 1", "1 // 2",
    "1e10", "9" * 170, "(" * 90 + "1" + ")" * 90,
])
def test_rejects_unsafe_or_unbounded_expressions(expression):
    with pytest.raises(ValueError):
        calculate(expression)
