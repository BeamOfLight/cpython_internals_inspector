"""Unit-тесты для fmt_set.py."""

import pytest
from prettytable import PrettyTable

from cpython_internals_inspector.formatters import fmt_set


# ---------------------------------------------------------------------------
# Фикстуры
# ---------------------------------------------------------------------------


@pytest.fixture
def structure_simple_set() -> dict:
    """SetStructure для set с двумя активными элементами."""
    return {
        "_info_ptr_smalltable": 0x6000,
        "_info_ptr_table": 0x5000,
        "_info_ptr": 0x6000,
        "_info_repr": "{'a', 'b'}",
        "_info_size_smalltable": 8,
        "_info_type_fill": "Py_ssize_t",
        "_info_type_finger": "Py_ssize_t",
        "_info_type_hash": "Py_hash_t",
        "_info_type_mask": "Py_ssize_t",
        "_info_type_py": "set",
        "_info_type_smalltable": "setentry[]",
        "_info_type_table": "setentry *",
        "_info_type_used": "Py_ssize_t",
        "_info_type": "PySetObject *",
        "_info_values_smalltable": ["a", "b", None, None, None, None, None, None],
        "_info_values_table": ["a", "b", None, None, None, None, None, None],
        "_info_item_struct_setentry": {
            "_info_tsize": 16,
            "_info_tsize_hash": 8,
            "_info_tsize_key": 8,
            "_info_type": "setentry",
            "_info_type_hash": "Py_hash_t",
            "_info_type_key": "PyObject *",
        },
        "fill": 2,
        "finger": 0,
        "hash": -1,
        "mask": 7,
        "smalltable": [
            {"hash": 0x1111, "key": 0x2000},
            {"hash": 0x2222, "key": 0x2001},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
        ],
        "table": [
            {"hash": 0x1111, "key": 0x2000},
            {"hash": 0x2222, "key": 0x2001},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
        ],
        "used": 2,
    }


@pytest.fixture
def structure_frozenset() -> dict:
    """SetStructure для frozenset с вычисленным хэшем."""
    return {
        "_info_ptr_smalltable": 0x6000,
        "_info_ptr_table": 0x5000,
        "_info_ptr": 0x6000,
        "_info_repr": "frozenset({'a', 'b'})",
        "_info_size_smalltable": 8,
        "_info_type_fill": "Py_ssize_t",
        "_info_type_finger": "Py_ssize_t",
        "_info_type_hash": "Py_hash_t",
        "_info_type_mask": "Py_ssize_t",
        "_info_type_py": "frozenset",
        "_info_type_smalltable": "setentry[]",
        "_info_type_table": "setentry *",
        "_info_type_used": "Py_ssize_t",
        "_info_type": "PySetObject *",
        "_info_values_smalltable": ["a", "b", None, None, None, None, None, None],
        "_info_values_table": ["a", "b", None, None, None, None, None, None],
        "_info_item_struct_setentry": {
            "_info_tsize": 16,
            "_info_tsize_hash": 8,
            "_info_tsize_key": 8,
            "_info_type": "setentry",
            "_info_type_hash": "Py_hash_t",
            "_info_type_key": "PyObject *",
        },
        "fill": 2,
        "finger": 0,
        "hash": 0xDEADBEEF,
        "mask": 7,
        "smalltable": [
            {"hash": 0x1111, "key": 0x2000},
            {"hash": 0x2222, "key": 0x2001},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
        ],
        "table": [
            {"hash": 0x1111, "key": 0x2000},
            {"hash": 0x2222, "key": 0x2001},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
            {"hash": 0, "key": None},
        ],
        "used": 2,
    }


@pytest.fixture
def structure_empty_set() -> dict:
    """SetStructure для пустого set."""
    return {
        "_info_ptr_smalltable": 0x6000,
        "_info_ptr_table": 0x5000,
        "_info_ptr": 0x6000,
        "_info_repr": "set()",
        "_info_size_smalltable": 8,
        "_info_type_fill": "Py_ssize_t",
        "_info_type_finger": "Py_ssize_t",
        "_info_type_hash": "Py_hash_t",
        "_info_type_mask": "Py_ssize_t",
        "_info_type_py": "set",
        "_info_type_smalltable": "setentry[]",
        "_info_type_table": "setentry *",
        "_info_type_used": "Py_ssize_t",
        "_info_type": "PySetObject *",
        "_info_values_smalltable": [None] * 8,
        "_info_values_table": [None] * 8,
        "_info_item_struct_setentry": {
            "_info_tsize": 16,
            "_info_tsize_hash": 8,
            "_info_tsize_key": 8,
            "_info_type": "setentry",
            "_info_type_hash": "Py_hash_t",
            "_info_type_key": "PyObject *",
        },
        "fill": 2,
        "finger": 0,
        "hash": -1,
        "mask": 7,
        "smalltable": [{"hash": 0, "key": None} for i in range(8)],
        "table": [{"hash": 0, "key": None} for i in range(8)],
        "used": 2,
    }


# ---------------------------------------------------------------------------
# _get_set_object_table
# ---------------------------------------------------------------------------


def test_get_set_object_table_returns_prettytable(structure_simple_set):
    table = fmt_set._get_set_object_table(structure_simple_set)
    assert isinstance(table, PrettyTable)


def test_get_set_object_table_contains_fields(structure_simple_set):
    table = fmt_set._get_set_object_table(structure_simple_set)
    text = str(table)
    for field in ("fill", "used", "mask", "hash", "finger", "table"):
        assert field in text


def test_get_set_object_table_hash_in_hex(structure_frozenset):
    table = fmt_set._get_set_object_table(structure_frozenset)
    text = str(table)
    assert "0xdeadbeef" in text


def test_get_set_object_table_mask_in_hex(structure_simple_set):
    table = fmt_set._get_set_object_table(structure_simple_set)
    text = str(table)
    # mask = 7 → 0x7
    assert "0x7" in text


def test_get_set_object_table_uses_table_ptr(structure_simple_set):
    table = fmt_set._get_set_object_table(structure_simple_set)
    text = str(table)
    assert "0x5000" in text


def test_get_set_object_table_does_not_mutate_source(structure_simple_set):
    original_hash = structure_simple_set["hash"]
    original_mask = structure_simple_set["mask"]
    fmt_set._get_set_object_table(structure_simple_set)
    assert structure_simple_set["hash"] == original_hash
    assert structure_simple_set["mask"] == original_mask


# ---------------------------------------------------------------------------
# _get_set_table_str
# ---------------------------------------------------------------------------


def test_get_set_table_str_returns_str(structure_simple_set):
    text = fmt_set._get_set_table_str(structure_simple_set)
    assert isinstance(text, str)


def test_get_set_table_str_title_default(structure_simple_set):
    text = fmt_set._get_set_table_str(structure_simple_set)
    assert "setentry *table" in text


def test_get_set_table_str_title_smalltable(structure_simple_set):
    text = fmt_set._get_set_table_str(structure_simple_set, is_smalltable=True)
    assert "setentry *smalltable" in text


def test_get_set_table_str_contains_active_keys(structure_simple_set):
    text = fmt_set._get_set_table_str(structure_simple_set)
    assert "a" in text
    assert "b" in text
    assert "0x2000" in text
    assert "0x2001" in text


def test_get_set_table_str_empty_slots_show_null(structure_empty_set):
    text = fmt_set._get_set_table_str(structure_empty_set)
    assert text.count("NULL") == 8


def test_get_set_table_str_uses_smalltable_key(structure_simple_set):
    text = fmt_set._get_set_table_str(structure_simple_set, is_smalltable=True)
    assert "a" in text
    assert "b" in text


# ---------------------------------------------------------------------------
# inspect_set
# ---------------------------------------------------------------------------


def test_inspect_set_returns_str(structure_simple_set):
    out = fmt_set.inspect_set(structure_simple_set)
    assert isinstance(out, str)
    assert out


def test_inspect_set_contains_greeting(structure_simple_set):
    out = fmt_set.inspect_set(structure_simple_set)
    assert out.startswith("type: set")


def test_inspect_set_contains_object_table(structure_simple_set):
    out = fmt_set.inspect_set(structure_simple_set)
    assert "PySetObject *object" in out


def test_inspect_set_contains_smalltable_table(structure_simple_set):
    out = fmt_set.inspect_set(structure_simple_set)
    assert "setentry *smalltable" in out


def test_inspect_set_contains_table_table(structure_simple_set):
    out = fmt_set.inspect_set(structure_simple_set)
    assert "setentry *table" in out


def test_inspect_set_sections_count(structure_simple_set):
    out = fmt_set.inspect_set(structure_simple_set)
    parts = out.split("\n\n")
    # greeting + object table + setentry + smalltable + table = 5 части
    assert len(parts) == 5


def test_inspect_frozenset_greeting(structure_frozenset):
    out = fmt_set.inspect_set(structure_frozenset)
    assert out.startswith("type: frozenset")


def test_inspect_frozenset_shows_hash(structure_frozenset):
    out = fmt_set.inspect_set(structure_frozenset)
    assert "0xdeadbeef" in out


def test_inspect_empty_set(structure_empty_set):
    out = fmt_set.inspect_set(structure_empty_set)
    assert "type: set" in out
    assert "setentry *smalltable" in out
    assert "setentry *table" in out
    assert out.count("NULL") >= 16  # 8 + 8
