"""Интеграционные тесты (int)."""

import pytest
from cpython_internals_inspector import inspect, show, compare


def test_integration_int_simple():
    out = inspect(42)
    assert "type: int" in out
    assert "PyLongObject *object" in out
    assert "digit[] ob_digit" in out


def test_integration_int_zero():
    out = inspect(0)
    assert "type: int" in out
    assert "PyLongObject *object" in out


def test_integration_int_negative():
    out = inspect(-42)
    assert "type: int" in out
    assert "42" in out


def test_integration_int_large():
    out = inspect(2**100)
    assert "type: int" in out
    assert "PyLongObject *object" in out


def test_integration_int_small():
    out = inspect(1)
    assert "type: int" in out
    assert "1" in out


def test_integration_int_negative_large():
    out = inspect(-(2**100))
    assert "type: int" in out


def test_integration_int_layout_marker():
    out = inspect(42)
    assert "legacy" in out or "compact" in out


def test_integration_int_with_bool():
    # bool — подкласс int, PyLong_Check проходит
    out = inspect(True)
    assert "PyLongObject *object" in out


def test_show_with_int():
    show(0)
    show(42)
    show(-42)


def test_compare():
    compare(1, 2)


def test_compare_incorrect_input():
    with pytest.raises(TypeError):
        compare(1, None)
