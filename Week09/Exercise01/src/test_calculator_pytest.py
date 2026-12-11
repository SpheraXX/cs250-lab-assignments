"""The same ideas with pytest: plain `assert`, parametrize, fixtures, pytest.raises and mocks."""
from unittest.mock import Mock

import pytest

from calculator import add, average, convert_price, divide


# ---------------------------------------------------------------- parametrize: one test, many cases
@pytest.mark.parametrize("a, b, expected", [
    (2, 4, 6),
    (-1, 1, 0),
    (0, 0, 0),
    (1_000_000, 1, 1_000_001),
    ("ab", "cd", "abcd"),          # add() also works for strings: worth knowing
])
def test_add(a, b, expected):
    assert add(a, b) == expected


def test_add_floats():
    assert add(0.1, 0.2) == pytest.approx(0.3)


@pytest.mark.parametrize("a, b, expected", [(10, 2, 5), (1, 4, 0.25), (-9, 3, -3)])
def test_divide(a, b, expected):
    assert divide(a, b) == expected


def test_divide_by_zero():
    with pytest.raises(ValueError, match="Division by zero"):
        divide(1, 0)


# ---------------------------------------------------------------- fixtures: shared test data
@pytest.fixture
def scores():
    return [7, 8, 9]


def test_average(scores):
    assert average(scores) == 8


def test_average_empty():
    with pytest.raises(ValueError, match="empty"):
        average([])


# ---------------------------------------------------------------- mocks: replace the outside world
@pytest.fixture
def rates():
    service = Mock()
    service.get_rate.return_value = 25_000          # pretend 1 USD = 25,000 VND
    return service


def test_convert_price_uses_the_rate(rates):
    assert convert_price(2, "VND", rates) == 50_000
    rates.get_rate.assert_called_once_with("VND")    # the service was asked exactly once


def test_convert_price_unknown_currency(rates):
    rates.get_rate.return_value = None
    with pytest.raises(LookupError, match="XYZ"):
        convert_price(1, "XYZ", rates)


def test_convert_price_rejects_negative_without_calling_the_service(rates):
    with pytest.raises(ValueError):
        convert_price(-1, "VND", rates)
    rates.get_rate.assert_not_called()


def test_convert_price_service_down(rates):
    rates.get_rate.side_effect = TimeoutError("rate service down")
    with pytest.raises(TimeoutError):
        convert_price(1, "VND", rates)
