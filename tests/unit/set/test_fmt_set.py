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
        "type": "PySetObject *",
        "type_py": "set",
        "repr": "{'a', 'b'}",
        "ptr": 0x6000,
        "is_frozen": False,
        "fill": 2,
        "fill_type": "Py_ssize_t",
        "used": 2,
        "used_type": "Py_ssize_t",
        "mask": 7,
        "mask_type": "Py_ssize_t",
        "hash": -1,
        "hash_type": "Py_hash_t",
        "finger": 0,
        "finger_type": "Py_ssize_t",
        "table_ptr": 0x5000,
        "table_type": "setentry *",
        "table": [
            {"idx": 0, "hash": 0x1111, "key_ptr": 0x2000, "key": "a"},
            {"idx": 1, "hash": 0x2222, "key_ptr": 0x2001, "key": "b"},
            {"idx": 2, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 3, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 4, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 5, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 6, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 7, "hash": 0, "key_ptr": None, "key": None},
        ],
        "smalltable_ptr": 0x6000,
        "smalltable_size": 8,
        "smalltable_type": "setentry[]",
        "smalltable": [
            {"idx": 0, "hash": 0x1111, "key_ptr": 0x2000, "key": "a"},
            {"idx": 1, "hash": 0x2222, "key_ptr": 0x2001, "key": "b"},
            {"idx": 2, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 3, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 4, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 5, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 6, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 7, "hash": 0, "key_ptr": None, "key": None},
        ],
    }


@pytest.fixture
def structure_frozenset() -> dict:
    """SetStructure для frozenset с вычисленным хэшем."""
    return {
        "type": "PySetObject *",
        "type_py": "frozenset",
        "repr": "frozenset({'a', 'b'})",
        "ptr": 0x6000,
        "is_frozen": True,
        "fill": 1,
        "fill_type": "Py_ssize_t",
        "used": 1,
        "used_type": "Py_ssize_t",
        "mask": 7,
        "mask_type": "Py_ssize_t",
        "hash": 0xDEADBEEF,
        "hash_type": "Py_hash_t",
        "finger": 0,
        "finger_type": "Py_ssize_t",
        "table_ptr": 0x5000,
        "table_type": "setentry *",
        "table": [
            {"idx": 0, "hash": 0xABCD, "key_ptr": 0x3000, "key": "x"},
            {"idx": 1, "hash": 0, "key_ptr": None, "key": None},
        ],
        "smalltable_ptr": 0x6000,
        "smalltable_size": 8,
        "smalltable_type": "setentry[]",
        "smalltable": [
            {"idx": 0, "hash": 0xABCD, "key_ptr": 0x3000, "key": "x"},
            {"idx": 1, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 2, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 3, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 4, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 5, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 6, "hash": 0, "key_ptr": None, "key": None},
            {"idx": 7, "hash": 0, "key_ptr": None, "key": None},
        ],
    }


@pytest.fixture
def structure_empty_set() -> dict:
    """SetStructure для пустого set."""
    return {
        "ptr": 0x6000,
        "repr": "{'a', 'b'}",
        "type": "PySetObject *",
        "type_py": "set",
        "is_frozen": False,
        "fill": 0,
        "fill_type": "Py_ssize_t",
        "used": 0,
        "used_type": "Py_ssize_t",
        "mask": 7,
        "mask_type": "Py_ssize_t",
        "hash": -1,
        "hash_type": "Py_hash_t",
        "finger": 0,
        "finger_type": "Py_ssize_t",
        "table_ptr": 0x5000,
        "table_type": "setentry *",
        "table": [
            {"idx": i, "hash": 0, "key_ptr": None, "key": None} for i in range(8)
        ],
        "smalltable_ptr": 0x6000,
        "smalltable_size": 8,
        "smalltable_type": "setentry[]",
        "smalltable": [
            {"idx": i, "hash": 0, "key_ptr": None, "key": None} for i in range(8)
        ],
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
# _format_setentry_key
# ---------------------------------------------------------------------------


def test_format_setentry_key_str():
    assert fmt_set._format_setentry_key({"key": "hello"}) == "hello"


def test_format_setentry_key_int():
    assert fmt_set._format_setentry_key({"key": 42}) == "42"


def test_format_setentry_key_none():
    assert fmt_set._format_setentry_key({"key": None}) == "NULL"


def test_format_setentry_key_missing():
    assert fmt_set._format_setentry_key({}) == "NULL"


def test_format_setentry_key_long_str_truncated():
    result = fmt_set._format_setentry_key({"key": "x" * 100})
    assert len(result) <= 20
    assert result.endswith("...")


def test_format_setentry_key_tuple():
    result = fmt_set._format_setentry_key({"key": (1, 2, 3)})
    assert result == "(1, 2, 3)"


# ---------------------------------------------------------------------------
# _get_set_table
# ---------------------------------------------------------------------------


def test_get_set_table_returns_prettytable(structure_simple_set):
    table = fmt_set._get_set_table(structure_simple_set)
    assert isinstance(table, PrettyTable)


def test_get_set_table_title_default(structure_simple_set):
    table = fmt_set._get_set_table(structure_simple_set)
    assert "setentry *table" in str(table)


def test_get_set_table_title_smalltable(structure_simple_set):
    table = fmt_set._get_set_table(structure_simple_set, is_smalltable=True)
    assert "setentry *smalltable" in str(table)


def test_get_set_table_row_count(structure_simple_set):
    table = fmt_set._get_set_table(structure_simple_set)
    assert len(table.rows) == 8


def test_get_set_table_contains_active_keys(structure_simple_set):
    text = str(fmt_set._get_set_table(structure_simple_set))
    assert "a" in text
    assert "b" in text
    assert "0x2000" in text
    assert "0x2001" in text


def test_get_set_table_empty_slots_show_null(structure_empty_set):
    text = str(fmt_set._get_set_table(structure_empty_set))
    assert text.count("NULL") == 8


def test_get_set_table_uses_smalltable_key(structure_simple_set):
    table = fmt_set._get_set_table(structure_simple_set, is_smalltable=True)
    text = str(table)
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
    # greeting + object table + smalltable + table = 4 части
    assert len(parts) == 4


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
