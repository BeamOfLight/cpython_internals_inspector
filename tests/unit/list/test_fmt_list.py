"""Unit-тесты для fmt_list.py."""

import pytest
from prettytable import PrettyTable

from cpython_internals_inspector.formatters import fmt_list


# ---------------------------------------------------------------------------
# Фикстуры
# ---------------------------------------------------------------------------


@pytest.fixture
def structure_simple_list() -> dict:
    """ListStructure для списка [10, 20, 30] с allocated=4."""
    return {
        "_info_type": "PyListObject *",
        "_info_type_py": "list",
        "_info_repr": "[10, 20, 30]",
        "_info_ptr": 0x7000,
        "ob_size": 3,
        "ob_size_type": "Py_ssize_t",
        "allocated": 4,
        "allocated_type": "Py_ssize_t",
        "ob_item_ptr": 0x8000,
        "ob_item_type": "PyObject **",
        "ob_item": [
            {"idx": 0, "_info_ptr": 0x1000, "value": 10},
            {"idx": 1, "_info_ptr": 0x2000, "value": 20},
            {"idx": 2, "_info_ptr": 0x3000, "value": 30},
        ],
    }


@pytest.fixture
def structure_empty_list() -> dict:
    """ListStructure для пустого списка."""
    return {
        "_info_type": "PyListObject *",
        "_info_type_py": "list",
        "_info_repr": "[]",
        "_info_ptr": 0x7000,
        "ob_size": 0,
        "ob_size_type": "Py_ssize_t",
        "allocated": 0,
        "allocated_type": "Py_ssize_t",
        "ob_item_ptr": None,
        "ob_item_type": "PyObject **",
        "ob_item": [],
    }


@pytest.fixture
def structure_list_with_none() -> dict:
    """ListStructure с None-значением в ob_item."""
    return {
        "_info_type": "PyListObject *",
        "_info_type_py": "list",
        "_info_repr": "[None]",
        "_info_ptr": 0x7000,
        "ob_size": 1,
        "ob_size_type": "Py_ssize_t",
        "allocated": 1,
        "allocated_type": "Py_ssize_t",
        "ob_item_ptr": 0x8000,
        "ob_item_type": "PyObject **",
        "ob_item": [
            {"idx": 0, "_info_ptr": None, "value": None},
        ],
    }


# ---------------------------------------------------------------------------
# _get_list_object_table
# ---------------------------------------------------------------------------


def test_get_list_object_table_returns_prettytable(structure_simple_list):
    table = fmt_list._get_list_object_table(structure_simple_list)
    assert isinstance(table, PrettyTable)


def test_get_list_object_table_contains_fields(structure_simple_list):
    table = fmt_list._get_list_object_table(structure_simple_list)
    text = str(table)
    for field in ("ob_size", "allocated", "ob_item"):
        assert field in text


def test_get_list_object_table_title(structure_simple_list):
    table = fmt_list._get_list_object_table(structure_simple_list)
    assert "PyListObject *object" in str(table)


def test_get_list_object_table_uses_ob_item_ptr(structure_simple_list):
    table = fmt_list._get_list_object_table(structure_simple_list)
    text = str(table)
    assert "0x8000" in text


def test_get_list_object_table_shows_sizes(structure_simple_list):
    table = fmt_list._get_list_object_table(structure_simple_list)
    text = str(table)
    assert "3" in text  # ob_size
    assert "4" in text  # allocated


def test_get_list_object_table_does_not_mutate_source(structure_simple_list):
    original_size = structure_simple_list["ob_size"]
    original_alloc = structure_simple_list["allocated"]
    fmt_list._get_list_object_table(structure_simple_list)
    assert structure_simple_list["ob_size"] == original_size
    assert structure_simple_list["allocated"] == original_alloc


# ---------------------------------------------------------------------------
# _format_list_item_value
# ---------------------------------------------------------------------------


def test_format_list_item_value_int():
    assert fmt_list._format_list_item_value({"value": 42}) == "42"


def test_format_list_item_value_str():
    assert fmt_list._format_list_item_value({"value": "hello"}) == "hello"


def test_format_list_item_value_none():
    assert fmt_list._format_list_item_value({"value": None}) == "NULL"


def test_format_list_item_value_missing():
    assert fmt_list._format_list_item_value({}) == "NULL"


def test_format_list_item_value_long_str_truncated():
    result = fmt_list._format_list_item_value({"value": "x" * 100})
    assert len(result) <= 20
    assert result.endswith("...")


def test_format_list_item_value_tuple():
    result = fmt_list._format_list_item_value({"value": (1, 2, 3)})
    assert result == "(1, 2, 3)"


# ---------------------------------------------------------------------------
# _get_list_items_table
# ---------------------------------------------------------------------------


def test_get_list_items_table_returns_prettytable(structure_simple_list):
    table = fmt_list._get_list_items_table(structure_simple_list)
    assert isinstance(table, PrettyTable)


def test_get_list_items_table_title(structure_simple_list):
    table = fmt_list._get_list_items_table(structure_simple_list)
    assert "PyObject **ob_item" in str(table)


def test_get_list_items_table_row_count(structure_simple_list):
    table = fmt_list._get_list_items_table(structure_simple_list)
    # allocated=4, но ob_item содержит только 3 элемента
    # функция должна дополнить до allocated
    assert len(table.rows) == 4


def test_get_list_items_table_contains_values(structure_simple_list):
    text = str(fmt_list._get_list_items_table(structure_simple_list))
    assert "10" in text
    assert "20" in text
    assert "30" in text
    assert "0x1000" in text
    assert "0x2000" in text
    assert "0x3000" in text


def test_get_list_items_table_pads_to_allocated(structure_simple_list):
    text = str(fmt_list._get_list_items_table(structure_simple_list))
    # Четвёртый слот (idx=3) должен быть NULL
    assert "NULL" in text


def test_get_list_items_table_empty_list(structure_empty_list):
    table = fmt_list._get_list_items_table(structure_empty_list)
    assert len(table.rows) == 0


def test_get_list_items_table_with_none_value(structure_list_with_none):
    text = str(fmt_list._get_list_items_table(structure_list_with_none))
    assert "NULL" in text


# ---------------------------------------------------------------------------
# inspect_list
# ---------------------------------------------------------------------------


def test_inspect_list_returns_str(structure_simple_list):
    out = fmt_list.inspect_list(structure_simple_list)
    assert isinstance(out, str)
    assert out


def test_inspect_list_contains_greeting(structure_simple_list):
    out = fmt_list.inspect_list(structure_simple_list)
    assert out.startswith("type: list")


def test_inspect_list_contains_object_table(structure_simple_list):
    out = fmt_list.inspect_list(structure_simple_list)
    assert "PyListObject *object" in out


def test_inspect_list_contains_items_table(structure_simple_list):
    out = fmt_list.inspect_list(structure_simple_list)
    assert "PyObject **ob_item" in out


def test_inspect_list_sections_count(structure_simple_list):
    out = fmt_list.inspect_list(structure_simple_list)
    parts = out.split("\n\n")
    # greeting + object table + items table = 3 части
    assert len(parts) == 3


def test_inspect_empty_list(structure_empty_list):
    out = fmt_list.inspect_list(structure_empty_list)
    assert "type: list" in out
    assert "PyListObject *object" in out
    assert "PyObject **ob_item" in out


def test_inspect_list_with_none_value(structure_list_with_none):
    out = fmt_list.inspect_list(structure_list_with_none)
    assert "NULL" in out
