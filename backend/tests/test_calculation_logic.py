import pytest
from app.services.calculations import compute_result


def test_addition():
    assert compute_result(2, 3, "add") == 5


def test_power():
    assert compute_result(2, 3, "pow") == 8


def test_modulus():
    assert compute_result(10, 3, "mod") == 1


def test_division_by_zero():
    with pytest.raises(ValueError):
        compute_result(5, 0, "div")


def test_modulus_by_zero():
    with pytest.raises(ValueError):
        compute_result(5, 0, "mod")