"""Интеграционные тесты для inspect (tuple)."""

from cpython_internals_inspector import inspect, show


def test_integration_tuple_simple():
    out = inspect((1, 2, 3))
    assert "type: tuple" in out
    assert "PyTupleObject *object" in out
    assert "PyObject **ob_item" in out


def test_integration_empty_tuple():
    out = inspect(())
    assert "type: tuple" in out
    assert "PyTupleObject *object" in out


def test_integration_tuple_single_element():
    out = inspect((42,))
    assert "42" in out


def test_integration_tuple_with_mixed_types():
    t = (1, "a", 3.14, (1, 2), None)
    out = inspect(t)
    assert "1" in out
    assert "a" in out
    assert "3.14" in out


def test_integration_tuple_with_none():
    out = inspect((None, None))
    assert "type: tuple" in out


def test_integration_large_tuple():
    t = tuple(f"cat_{i}" for i in range(100))
    out = inspect(t)
    assert "cat_99" in out
    assert "cat_100" not in out
    assert "PyTupleObject *object" in out


def test_integration_nested_tuple():
    out = inspect(((1, 2), (3, 4)))
    assert "type: tuple" in out
    assert "(1, 2)" in out
    assert "(3, 4)" in out


def test_integration_tuple_with_dict():
    out = inspect(({"a": 1},))
    assert "type: tuple" in out
    assert "PyTupleObject *object" in out


def test_integration_tuple_with_list():
    out = inspect(([1, 2],))
    assert "type: tuple" in out
    assert "[1, 2]" in out


def test_show_with_tuple():
    show(())
    show((1, 2, 3))
