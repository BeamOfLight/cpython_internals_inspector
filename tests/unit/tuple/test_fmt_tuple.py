"""Unit-тесты для fmt_tuple.py."""

import pytest
from prettytable import PrettyTable

from cpython_internals_inspector.formatters import fmt_tuple
from cpython_internals_inspector.formatters.fmt_tuple import TupleFormatter


# ---------------------------------------------------------------------------
# Фикстуры
# ---------------------------------------------------------------------------


@pytest.fixture
def out_simple_tuple() -> str:
    """Отчёт для кортежа (10, 20, 30)."""
    return TupleFormatter((10, 20, 30)).inspect()


@pytest.fixture
def structure_simple_tuple() -> dict:
    """TupleStructure для кортежа (10, 20, 30)."""
    return {
        "_info_item_tsize_ob_item": 8,
        "_info_ptr_ob_item": 0x8000,
        "_info_ptr": 0x7000,
        "_info_repr": "(10, 20, 30)",
        "_info_tsize_ob_item_table": 24,
        "_info_type_ob_item": "PyObject **",
        "_info_type_ob_size": "Py_ssize_t",
        "_info_type_py": "tuple",
        "_info_type": "PyTupleObject *",
        "_info_values_ob_item": [10, 20, 30],
        "ob_item": [0x1000, 0x2000, 0x3000],
        "ob_size": 3,
    }


@pytest.fixture
def structure_empty_tuple() -> dict:
    """TupleStructure для пустого кортежа ()."""
    return {
        "_info_item_tsize_ob_item": 8,
        "_info_ptr_ob_item": 0x8000,
        "_info_ptr": 0x7000,
        "_info_repr": "()",
        "_info_tsize_ob_item_table": 0,
        "_info_type_ob_item": "PyObject **",
        "_info_type_ob_size": "Py_ssize_t",
        "_info_type_py": "tuple",
        "_info_type": "PyTupleObject *",
        "_info_values_ob_item": [],
        "ob_item": [],
        "ob_size": 0,
    }


@pytest.fixture
def structure_tuple_with_none() -> dict:
    """TupleStructure для кортежа (None,)."""
    return {
        "_info_item_tsize_ob_item": 8,
        "_info_ptr_ob_item": 0x8000,
        "_info_ptr": 0x7000,
        "_info_repr": "(None,)",
        "_info_tsize_ob_item_table": 8,
        "_info_type_ob_item": "PyObject **",
        "_info_type_ob_size": "Py_ssize_t",
        "_info_type_py": "tuple",
        "_info_type": "PyTupleObject *",
        "_info_values_ob_item": [None],
        "ob_item": [None],
        "ob_size": 1,
    }


# ---------------------------------------------------------------------------
# _get_tuple_object_table
# ---------------------------------------------------------------------------


def test_get_tuple_object_table_returns_prettytable(structure_simple_tuple):
    table = fmt_tuple._get_tuple_object_table(structure_simple_tuple)
    assert isinstance(table, PrettyTable)


def test_get_tuple_object_table_contains_fields(structure_simple_tuple):
    text = str(fmt_tuple._get_tuple_object_table(structure_simple_tuple))
    for field in ("ob_size", "ob_item"):
        assert field in text


def test_get_tuple_object_table_title(structure_simple_tuple):
    table = fmt_tuple._get_tuple_object_table(structure_simple_tuple)
    assert "PyTupleObject *object" in str(table)


def test_get_tuple_object_table_uses_ob_item_ptr(structure_simple_tuple):
    text = str(fmt_tuple._get_tuple_object_table(structure_simple_tuple))
    assert "0x8000" in text


def test_get_tuple_object_table_no_allocated(structure_simple_tuple):
    text = str(fmt_tuple._get_tuple_object_table(structure_simple_tuple))
    # Слово "allocated" встречается только в комментарии
    assert text.count("allocated") == 1


def test_get_tuple_object_table_does_not_mutate_source(structure_simple_tuple):
    original = structure_simple_tuple["ob_size"]
    fmt_tuple._get_tuple_object_table(structure_simple_tuple)
    assert structure_simple_tuple["ob_size"] == original


def test_get_tuple_object_table_comments_disabled(structure_simple_tuple):
    text = str(
        fmt_tuple._get_tuple_object_table(structure_simple_tuple, show_comments=False)
    )
    assert "allocated" not in text


# ---------------------------------------------------------------------------
# _get_tuple_items_table_str
# ---------------------------------------------------------------------------


def test_get_tuple_items_table_str_returns_str(structure_simple_tuple):
    text = fmt_tuple._get_tuple_items_table_str(structure_simple_tuple)
    assert isinstance(text, str)


def test_get_tuple_items_table_str_title(structure_simple_tuple):
    text = fmt_tuple._get_tuple_items_table_str(structure_simple_tuple)
    assert "PyObject **ob_item" in text


def test_get_tuple_items_table_str_contains_values(structure_simple_tuple):
    text = fmt_tuple._get_tuple_items_table_str(structure_simple_tuple)
    assert "10" in text
    assert "20" in text
    assert "30" in text
    assert "0x1000" in text
    assert "0x2000" in text
    assert "0x3000" in text


def test_get_tuple_items_table_str_with_none_value(structure_tuple_with_none):
    text = fmt_tuple._get_tuple_items_table_str(structure_tuple_with_none)
    assert "NULL" in text


def test_get_tuple_items_table_str_empty_tuple(structure_empty_tuple):
    text = fmt_tuple._get_tuple_items_table_str(structure_empty_tuple)
    assert isinstance(text, str)
    assert "PyObject **ob_item" in text


# ---------------------------------------------------------------------------
# TupleFormatter / inspect
# ---------------------------------------------------------------------------


def test_inspect_tuple_returns_str(out_simple_tuple):
    assert isinstance(out_simple_tuple, str)
    assert out_simple_tuple


def test_inspect_tuple_contains_greeting(out_simple_tuple):
    assert out_simple_tuple.startswith("type: tuple")


def test_inspect_tuple_contains_object_table(out_simple_tuple):
    assert "PyTupleObject *object" in out_simple_tuple


def test_inspect_tuple_contains_items_table(out_simple_tuple):
    assert "PyObject **ob_item" in out_simple_tuple


def test_inspect_tuple_sections_count(out_simple_tuple):
    parts = out_simple_tuple.split("\n\n")
    # greeting + object table + items table = 3 части
    assert len(parts) == 3


def test_inspect_empty_tuple():
    out = TupleFormatter(tuple()).inspect()
    assert "type: tuple" in out
    assert "PyTupleObject *object" in out
    assert "PyObject **ob_item" in out


def test_inspect_tuple_with_none_value():
    out = TupleFormatter((None,)).inspect()
    assert "None" in out


def test_formatter_rejects_non_tuple():
    with pytest.raises(TypeError):
        TupleFormatter([1, 2, 3])


def test_formatter_rejects_str():
    with pytest.raises(TypeError):
        TupleFormatter("abc")
