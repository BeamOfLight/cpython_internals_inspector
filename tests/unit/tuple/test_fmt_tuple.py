"""Unit-тесты для fmt_tuple.py."""

import pytest
from prettytable import PrettyTable

from cpython_internals_inspector.formatters import fmt_tuple


@pytest.fixture
def structure_simple_tuple() -> dict:
    """TupleStructure для кортежа (10, 20, 30)."""
    return {
        "_info_type": "PyTupleObject *",
        "_info_type_py": "tuple",
        "_info_repr": "(10, 20, 30)",
        "_info_ptr": 0x7000,
        "_info_type_ob_size": "Py_ssize_t",
        "_info_ptr_ob_item": 0x8000,
        "_info_type_ob_item": "PyObject **",
        "_info_values_ob_item": [10, 20, 30],
        "ob_item": [0x1000, 0x2000, 0x3000],
        "ob_size": 3,
    }


@pytest.fixture
def structure_empty_tuple() -> dict:
    return {
        "_info_type": "PyTupleObject *",
        "_info_type_py": "tuple",
        "_info_repr": "()",
        "_info_ptr": 0x7000,
        "_info_type_ob_size": "Py_ssize_t",
        "_info_ptr_ob_item": 0x8000,
        "_info_type_ob_item": "PyObject **",
        "_info_values_ob_item": [10, 20, 30],
        "ob_item": [],
        "ob_size": 0,
    }


@pytest.fixture
def structure_tuple_with_none() -> dict:
    return {
        "_info_type": "PyTupleObject *",
        "_info_type_py": "tuple",
        "_info_repr": "(None,)",
        "_info_ptr": 0x7000,
        "_info_type_ob_size": "Py_ssize_t",
        "_info_ptr_ob_item": 0x8000,
        "_info_type_ob_item": "PyObject **",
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
    # `Allocated` only from comments
    assert text.count("allocated") == 1


def test_get_tuple_object_table_does_not_mutate_source(structure_simple_tuple):
    original = structure_simple_tuple["ob_size"]
    fmt_tuple._get_tuple_object_table(structure_simple_tuple)
    assert structure_simple_tuple["ob_size"] == original


# ---------------------------------------------------------------------------
# _get_tuple_items_table
# ---------------------------------------------------------------------------


def test_get_tuple_items_table_returns_prettytable(structure_simple_tuple):
    table = fmt_tuple._get_tuple_items_table(structure_simple_tuple)
    assert isinstance(table, PrettyTable)


def test_get_tuple_items_table_title(structure_simple_tuple):
    table = fmt_tuple._get_tuple_items_table(structure_simple_tuple)
    assert "PyObject **ob_item" in str(table)


def test_get_tuple_items_table_row_count(structure_simple_tuple):
    table = fmt_tuple._get_tuple_items_table(structure_simple_tuple)
    assert len(table.rows) == 3


def test_get_tuple_items_table_contains_values(structure_simple_tuple):
    text = str(fmt_tuple._get_tuple_items_table(structure_simple_tuple))
    assert "10" in text
    assert "20" in text
    assert "30" in text
    assert "0x1000" in text
    assert "0x2000" in text
    assert "0x3000" in text


def test_get_tuple_items_table_empty(structure_empty_tuple):
    table = fmt_tuple._get_tuple_items_table(structure_empty_tuple)
    assert len(table.rows) == 0


def test_get_tuple_items_table_with_none_value(structure_tuple_with_none):
    text = str(fmt_tuple._get_tuple_items_table(structure_tuple_with_none))
    assert "NULL" in text


# ---------------------------------------------------------------------------
# inspect_tuple
# ---------------------------------------------------------------------------


def test_inspect_tuple_returns_str(structure_simple_tuple):
    out = fmt_tuple.inspect_tuple(structure_simple_tuple)
    assert isinstance(out, str)
    assert out


def test_inspect_tuple_contains_greeting(structure_simple_tuple):
    out = fmt_tuple.inspect_tuple(structure_simple_tuple)
    assert out.startswith("type: tuple")


def test_inspect_tuple_contains_object_table(structure_simple_tuple):
    out = fmt_tuple.inspect_tuple(structure_simple_tuple)
    assert "PyTupleObject *object" in out


def test_inspect_tuple_contains_items_table(structure_simple_tuple):
    out = fmt_tuple.inspect_tuple(structure_simple_tuple)
    assert "PyObject **ob_item" in out


def test_inspect_tuple_sections_count(structure_simple_tuple):
    out = fmt_tuple.inspect_tuple(structure_simple_tuple)
    parts = out.split("\n\n")
    # greeting + object table + items table = 3 части
    assert len(parts) == 3


def test_inspect_empty_tuple(structure_empty_tuple):
    out = fmt_tuple.inspect_tuple(structure_empty_tuple)
    assert "type: tuple" in out
    assert "PyTupleObject *object" in out
    assert "PyObject **ob_item" in out


def test_inspect_tuple_with_none_value(structure_tuple_with_none):
    out = fmt_tuple.inspect_tuple(structure_tuple_with_none)
    assert "NULL" in out
