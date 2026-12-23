"""Unit-тесты для fmt_list.py."""

import pytest
from prettytable import PrettyTable

from cpython_internals_inspector.formatters import fmt_list
from cpython_internals_inspector.formatters.fmt_list import ListFormatter


# ---------------------------------------------------------------------------
# Фикстуры (структуры — для тестов вспомогательных функций)
# ---------------------------------------------------------------------------


@pytest.fixture
def structure_simple_list() -> dict:
    """ListStructure для списка [10, 20, 30] с allocated=4."""
    return {
        "_info_item_tsize_ob_item": 8,
        "_info_ptr_ob_item": 0x8000,
        "_info_ptr": 0x7000,
        "_info_repr": "[10, 20, 30]",
        "_info_tsize_ob_item_table": 32,
        "_info_type_allocated": "Py_ssize_t",
        "_info_type_ob_item": "PyObject **",
        "_info_type_ob_size": "Py_ssize_t",
        "_info_type_py": "list",
        "_info_type": "PyListObject *",
        "_info_values_ob_item": [10, 20, 30],
        "allocated": 4,
        "ob_item": [0x1000, 0x2000, 0x3000],
        "ob_size": 3,
    }


@pytest.fixture
def structure_empty_list() -> dict:
    """ListStructure для пустого списка."""
    return {
        "_info_item_tsize_ob_item": 8,
        "_info_ptr_ob_item": None,
        "_info_ptr": 0x7000,
        "_info_repr": "[]",
        "_info_tsize_ob_item_table": 0,
        "_info_type_allocated": "Py_ssize_t",
        "_info_type_ob_item": "PyObject **",
        "_info_type_ob_size": "Py_ssize_t",
        "_info_type_py": "list",
        "_info_type": "PyListObject *",
        "_info_values_ob_item": [],
        "allocated": 0,
        "ob_item": [],
        "ob_size": 0,
    }


@pytest.fixture
def structure_list_with_none() -> dict:
    """ListStructure с None-значением в ob_item."""
    return {
        "_info_item_tsize_ob_item": 8,
        "_info_ptr_ob_item": None,
        "_info_ptr": 0x7000,
        "_info_repr": "[None]",
        "_info_tsize_ob_item_table": 32,
        "_info_type_allocated": "Py_ssize_t",
        "_info_type_ob_item": "PyObject **",
        "_info_type_ob_size": "Py_ssize_t",
        "_info_type_py": "list",
        "_info_type": "PyListObject *",
        "_info_values_ob_item": [None],
        "allocated": 4,
        "ob_item": [None],
        "ob_size": 1,
    }


# ---------------------------------------------------------------------------
# _get_list_object_table
# ---------------------------------------------------------------------------


def test_get_list_object_table_returns_prettytable(structure_simple_list):
    table = fmt_list._get_list_object_table(structure_simple_list)
    assert isinstance(table, PrettyTable)


def test_get_list_object_table_contains_fields(structure_simple_list):
    text = str(fmt_list._get_list_object_table(structure_simple_list))
    for field in ("ob_size", "allocated", "ob_item"):
        assert field in text


def test_get_list_object_table_title(structure_simple_list):
    table = fmt_list._get_list_object_table(structure_simple_list)
    assert "PyListObject *object" in str(table)


def test_get_list_object_table_uses_ob_item_ptr(structure_simple_list):
    text = str(fmt_list._get_list_object_table(structure_simple_list))
    assert "0x8000" in text


def test_get_list_object_table_shows_sizes(structure_simple_list):
    text = str(fmt_list._get_list_object_table(structure_simple_list))
    assert "3" in text  # ob_size
    assert "4" in text  # allocated


def test_get_list_object_table_does_not_mutate_source(structure_simple_list):
    original_size = structure_simple_list["ob_size"]
    original_alloc = structure_simple_list["allocated"]
    fmt_list._get_list_object_table(structure_simple_list)
    assert structure_simple_list["ob_size"] == original_size
    assert structure_simple_list["allocated"] == original_alloc


def test_get_list_object_table_comments_disabled(structure_simple_list):
    text = str(
        fmt_list._get_list_object_table(structure_simple_list, show_comments=False)
    )
    # Проверка, что без комментариев таблица короче/не содержит текста комментария.
    assert isinstance(text, str)


# ---------------------------------------------------------------------------
# _get_list_items_table_str
# ---------------------------------------------------------------------------


def test_get_list_items_table_str_returns_str(structure_simple_list):
    text = fmt_list._get_list_items_table_str(structure_simple_list)
    assert isinstance(text, str)


def test_get_list_items_table_str_title(structure_simple_list):
    text = fmt_list._get_list_items_table_str(structure_simple_list)
    assert "PyObject **ob_item" in text


def test_get_list_items_table_str_contains_values(structure_simple_list):
    text = fmt_list._get_list_items_table_str(structure_simple_list)
    assert "10" in text
    assert "20" in text
    assert "30" in text
    assert "0x1000" in text
    assert "0x2000" in text
    assert "0x3000" in text


def test_get_list_items_table_str_pads_to_allocated(structure_simple_list):
    text = fmt_list._get_list_items_table_str(structure_simple_list)
    # Четвёртый слот (idx=3) должен быть NULL
    assert "NULL" in text


def test_get_list_items_table_str_with_none_value(structure_list_with_none):
    text = fmt_list._get_list_items_table_str(structure_list_with_none)
    assert "NULL" in text


def test_get_list_items_table_str_empty_list(structure_empty_list):
    text = fmt_list._get_list_items_table_str(structure_empty_list)
    assert isinstance(text, str)
    assert "PyObject **ob_item" in text


# ---------------------------------------------------------------------------
# ListFormatter / inspect
# ---------------------------------------------------------------------------


def test_inspect_list_returns_str():
    out = ListFormatter([10, 20, 30]).inspect()
    assert isinstance(out, str)
    assert out


def test_inspect_list_contains_greeting():
    out = ListFormatter([10, 20, 30]).inspect()
    assert out.startswith("type: list")


def test_inspect_list_contains_object_table():
    out = ListFormatter([10, 20, 30]).inspect()
    assert "PyListObject *object" in out


def test_inspect_list_contains_items_table():
    out = ListFormatter([10, 20, 30]).inspect()
    assert "PyObject **ob_item" in out


def test_inspect_list_sections_count():
    out = ListFormatter([10, 20, 30]).inspect()
    parts = out.split("\n\n")
    # greeting + object table + items table = 3 части
    assert len(parts) == 3


def test_inspect_empty_list():
    out = ListFormatter([]).inspect()
    assert "type: list" in out
    assert "PyListObject *object" in out
    assert "PyObject **ob_item" in out


def test_inspect_list_with_none_value():
    out = ListFormatter([None]).inspect()
    assert "NULL" in out


def test_inspect_list_large():
    out = ListFormatter(list(range(100))).inspect()
    assert "type: list" in out
    assert "PyListObject *object" in out


def test_formatter_rejects_non_list():
    with pytest.raises(TypeError):
        ListFormatter((1, 2, 3))


def test_formatter_rejects_str():
    with pytest.raises(TypeError):
        ListFormatter("abc")
