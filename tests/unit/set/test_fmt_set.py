"""Unit-тесты для fmt_set.py."""

import pytest
from prettytable import PrettyTable

from cpython_internals_inspector.formatters import fmt_set
from cpython_internals_inspector.formatters.fmt_set import SetFormatter


# ---------------------------------------------------------------------------
# Фикстуры (структуры — для тестов вспомогательных функций)
# ---------------------------------------------------------------------------


def _make_setentry_struct() -> dict:
    return {
        "_info_tsize": 16,
        "_info_tsize__hash": 8,
        "_info_tsize_key": 8,
        "_info_type": "setentry",
        "_info_type__hash": "Py_hash_t",
        "_info_type_key": "PyObject *",
    }


def _make_smalltable(active: int = 2) -> list[dict]:
    rows = []
    for i in range(8):
        if i < active:
            rows.append({"hash": 0x1111 + i, "key": 0x2000 + i})
        else:
            rows.append({"hash": 0, "key": None})
    return rows


@pytest.fixture
def structure_simple_set() -> dict:
    """SetStructure для set с двумя активными элементами."""
    smalltable = _make_smalltable(active=2)
    return {
        "_info_ptr__smalltable": 0x6000,
        "_info_ptr__table": 0x5000,
        "_info_ptr": 0x6000,
        "_info_repr": "{'a', 'b'}",
        "_info_bytes__smalltable": 8,
        "_info_bytes__table": 0,
        "_info_type__fill": "Py_ssize_t",
        "_info_type__finger": "Py_ssize_t",
        "_info_type__hash": "Py_hash_t",
        "_info_type__mask": "Py_ssize_t",
        "_info_type_py": "set",
        "_info_type__smalltable": "setentry[]",
        "_info_type__table": "setentry *",
        "_info_type__used": "Py_ssize_t",
        "_info_type": "PySetObject *",
        "_info_values__smalltable": ["a", "b"] + [None] * 6,
        "_info_values__table": ["a", "b"] + [None] * 6,
        "_info_item_struct__setentry": _make_setentry_struct(),
        "fill": 2,
        "finger": 0,
        "hash": -1,
        "mask": 7,
        "smalltable": smalltable,
        "table": smalltable,
        "used": 2,
    }


@pytest.fixture
def structure_frozenset() -> dict:
    """SetStructure для frozenset с вычисленным хэшем."""
    smalltable = _make_smalltable(active=2)
    return {
        "_info_ptr__smalltable": 0x6000,
        "_info_ptr__table": 0x5000,
        "_info_ptr": 0x6000,
        "_info_repr": "frozenset({'a', 'b'})",
        "_info_bytes__smalltable": 8,
        "_info_bytes__table": 0,
        "_info_type__fill": "Py_ssize_t",
        "_info_type__finger": "Py_ssize_t",
        "_info_type__hash": "Py_hash_t",
        "_info_type__mask": "Py_ssize_t",
        "_info_type_py": "frozenset",
        "_info_type__smalltable": "setentry[]",
        "_info_type__table": "setentry *",
        "_info_type__used": "Py_ssize_t",
        "_info_type": "PySetObject *",
        "_info_values__smalltable": ["a", "b"] + [None] * 6,
        "_info_values__table": ["a", "b"] + [None] * 6,
        "_info_item_struct__setentry": _make_setentry_struct(),
        "fill": 2,
        "finger": 0,
        "hash": 0xDEADBEEF,
        "mask": 7,
        "smalltable": smalltable,
        "table": smalltable,
        "used": 2,
    }


@pytest.fixture
def structure_empty_set() -> dict:
    """SetStructure для пустого set."""
    empty_table = [{"hash": 0, "key": None} for _ in range(8)]
    return {
        "_info_ptr__smalltable": 0x6000,
        "_info_ptr__table": 0x5000,
        "_info_ptr": 0x6000,
        "_info_repr": "set()",
        "_info_bytes__smalltable": 8,
        "_info_bytes__table": 0,
        "_info_type__fill": "Py_ssize_t",
        "_info_type__finger": "Py_ssize_t",
        "_info_type__hash": "Py_hash_t",
        "_info_type__mask": "Py_ssize_t",
        "_info_type_py": "set",
        "_info_type__smalltable": "setentry[]",
        "_info_type__table": "setentry *",
        "_info_type__used": "Py_ssize_t",
        "_info_type": "PySetObject *",
        "_info_values__smalltable": [None] * 8,
        "_info_values__table": [None] * 8,
        "_info_item_struct__setentry": _make_setentry_struct(),
        "fill": 0,
        "finger": 0,
        "hash": -1,
        "mask": 7,
        "smalltable": empty_table,
        "table": empty_table,
        "used": 0,
    }


# ---------------------------------------------------------------------------
# _get_set_object_table
# ---------------------------------------------------------------------------


def test_get_set_object_table_returns_prettytable(structure_simple_set):
    table = fmt_set._get_set_object_table(structure_simple_set)
    assert isinstance(table, PrettyTable)


def test_get_set_object_table_contains_fields(structure_simple_set):
    text = str(fmt_set._get_set_object_table(structure_simple_set))
    for field in ("fill", "used", "mask", "hash", "finger", "table"):
        assert field in text


def test_get_set_object_table_hash_in_hex(structure_frozenset):
    text = str(fmt_set._get_set_object_table(structure_frozenset))
    assert "0xdeadbeef" in text


def test_get_set_object_table_mask_in_hex(structure_simple_set):
    text = str(fmt_set._get_set_object_table(structure_simple_set))
    assert "0x7" in text


def test_get_set_object_table_uses_table_ptr(structure_simple_set):
    text = str(fmt_set._get_set_object_table(structure_simple_set))
    assert "0x5000" in text


def test_get_set_object_table_does_not_mutate_source(structure_simple_set):
    original_hash = structure_simple_set["hash"]
    original_mask = structure_simple_set["mask"]
    fmt_set._get_set_object_table(structure_simple_set)
    assert structure_simple_set["hash"] == original_hash
    assert structure_simple_set["mask"] == original_mask


def test_get_set_object_table_comments_disabled(structure_simple_set):
    text = str(fmt_set._get_set_object_table(structure_simple_set, show_comments=False))
    assert isinstance(text, str)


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
# SetFormatter / inspect
# ---------------------------------------------------------------------------


def test_inspect_set_returns_str():
    out = SetFormatter({"a", "b"}).inspect()
    assert isinstance(out, str)
    assert out


def test_inspect_set_contains_greeting():
    out = SetFormatter({"a", "b"}).inspect()
    assert out.startswith("type: set")


def test_inspect_set_contains_object_table():
    out = SetFormatter({"a", "b"}).inspect()
    assert "PySetObject *object" in out


def test_inspect_set_contains_smalltable_table():
    out = SetFormatter({"a", "b"}).inspect()
    assert "setentry *smalltable" in out


def test_inspect_set_contains_table_table():
    out = SetFormatter(set("abcdefgh")).inspect()
    assert "setentry *table" in out


def test_inspect_set_small_set_sections_count():
    out = SetFormatter({"a", "b"}).inspect()
    parts = out.split("\n\n")
    # greeting + object table + setentry + smalltable = 4 части.
    assert len(parts) == 4


def test_inspect_set_medium_set_sections_count():
    out = SetFormatter(set("abcdefgh")).inspect()
    parts = out.split("\n\n")
    # greeting + object table + setentry + smalltable + table = 5 частей.
    assert len(parts) == 5


def test_inspect_frozenset_greeting():
    out = SetFormatter(frozenset({"a", "b"})).inspect()
    assert out.startswith("type: frozenset")


def test_inspect_frozenset_shows_hash():
    out = SetFormatter(frozenset({"a", "b"})).inspect()
    assert (
        "0x" in out
    )  # hash присутствует (конкретное значение зависит от PYTHONHASHSEED)


def test_inspect_empty_set():
    out = SetFormatter(set()).inspect()
    assert "type: set" in out
    assert "setentry *smalltable" in out
    assert out.count("NULL") >= 9  # 8 + 1


def test_formatter_rejects_non_set():
    with pytest.raises(TypeError):
        SetFormatter([1, 2, 3])


def test_formatter_rejects_dict():
    with pytest.raises(TypeError):
        SetFormatter({"a": 1})
