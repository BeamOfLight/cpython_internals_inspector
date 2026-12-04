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
        "type": "PySetObject * (set)",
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
    }


@pytest.fixture
def structure_frozenset() -> dict:
    """SetStructure для frozenset с вычисленным хэшем."""
    return {
        "type": "PySetObject * (frozenset)",
        "fill": 1,
        "fill_type": "Py_ssize_t",
        "used": 1,
        "used_type": "Py_ssize_t",
        "mask": 7,
        "mask_type": "Py_ssize_t",
        "hash": 0xdeadbeef,
        "hash_type": "Py_hash_t",
        "finger": 0,
        "finger_type": "Py_ssize_t",
        "table_ptr": 0x5000,
        "table_type": "setentry *",
        "table": [
            {"idx": 0, "hash": 0xabcd, "key_ptr": 0x3000, "key": "x"},
            {"idx": 1, "hash": 0, "key_ptr": None, "key": None},
        ],
    }


@pytest.fixture
def structure_empty_set() -> dict:
    """SetStructure для пустого set."""
    return {
        "type": "PySetObject * (set)",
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
            {"idx": i, "hash": 0, "key_ptr": None, "key": None}
            for i in range(8)
        ],
    }


# ---------------------------------------------------------------------------
# _get_set_object_table
# ---------------------------------------------------------------------------

def test_get_set_object_table_simple(structure_simple_set):
    table = fmt_set._get_set_object_table(structure_simple_set)
    assert isinstance(table, PrettyTable)
    text = str(table)
    assert "PySetObject * (set)object" in text
    for field in ("fill", "used", "mask", "hash", "finger", "table"):
        assert field in text


def test_get_set_object_table_frozenset(structure_frozenset):
    table = fmt_set._get_set_object_table(structure_frozenset)
    text = str(table)
    assert "PySetObject * (frozenset)object" in text
    # Хэш frozenset должен быть виден
    assert "0xdeadbeef" in text


def test_get_set_object_table_shows_table_ptr(structure_simple_set):
    """Для поля table должен подставляться table_ptr, а не пустой dict."""
    table = fmt_set._get_set_object_table(structure_simple_set)
    text = str(table)
    assert "0x5000" in text


# ---------------------------------------------------------------------------
# _format_setentry_key
# ---------------------------------------------------------------------------

def test_format_setentry_key_active_str():
    entry = {"key": "hello"}
    assert fmt_set._format_setentry_key(entry) == "hello"


def test_format_setentry_key_active_int():
    entry = {"key": 42}
    assert fmt_set._format_setentry_key(entry) == "42"


def test_format_setentry_key_none():
    entry = {"key": None}
    assert fmt_set._format_setentry_key(entry) == "NULL"


def test_format_setentry_key_long_str_truncated():
    entry = {"key": "x" * 100}
    result = fmt_set._format_setentry_key(entry)
    assert len(result) <= 20
    assert result.endswith("...")


def test_format_setentry_key_missing_key():
    """Если ключа 'key' нет вовсе — трактуется как None."""
    assert fmt_set._format_setentry_key({}) == "NULL"


# ---------------------------------------------------------------------------
# _get_set_table
# ---------------------------------------------------------------------------

def test_get_set_table_simple(structure_simple_set):
    table = fmt_set._get_set_table(structure_simple_set)
    text = str(table)
    assert "setentry *table" in text
    # Заголовки
    for col in ("n", "hash", "key_ptr", "comment_key"):
        assert col in text
    # Активные ключи в комментариях
    assert "a" in text
    assert "b" in text
    # Адреса ключей
    assert "0x2000" in text
    assert "0x2001" in text


def test_get_set_table_empty_slots_show_null(structure_empty_set):
    table = fmt_set._get_set_table(structure_empty_set)
    text = str(table)
    # 8 пустых слотов — все key_ptr == NULL
    assert text.count("NULL") == 8


def test_get_set_table_row_count(structure_simple_set):
    table = fmt_set._get_set_table(structure_simple_set)
    # mask = 7 → 8 строк
    assert len(table.rows) == 8


def test_get_set_table_frozenset(structure_frozenset):
    table = fmt_set._get_set_table(structure_frozenset)
    text = str(table)
    assert "x" in text
    assert "0xabcd" in text


# ---------------------------------------------------------------------------
# inspect_set
# ---------------------------------------------------------------------------

def test_inspect_set_simple(structure_simple_set):
    obj = {"a", "b"}
    out = fmt_set.inspect_set(obj, structure_simple_set)
    assert "cpython_internals_inspector(set)" in out
    assert "PySetObject * (set)object" in out
    assert "setentry *table" in out


def test_inspect_set_frozenset(structure_frozenset):
    obj = frozenset({"x"})
    out = fmt_set.inspect_set(obj, structure_frozenset)
    assert "cpython_internals_inspector(frozenset)" in out
    assert "PySetObject * (frozenset)object" in out
    assert "0xdeadbeef" in out


def test_inspect_set_empty(structure_empty_set):
    obj = set()
    out = fmt_set.inspect_set(obj, structure_empty_set)
    assert "cpython_internals_inspector(set)" in out
    # Пустое множество — таблица всё равно выводится (8 пустых слотов)
    assert "setentry *table" in out
    assert out.count("NULL") >= 8


def test_inspect_set_contains_greeting_and_tables(structure_simple_set):
    obj = {"a", "b"}
    out = fmt_set.inspect_set(obj, structure_simple_set)
    # greeting + 2 таблицы, разделённые пустой строкой
    parts = out.split("\n\n")
    assert len(parts) == 3
    assert parts[0].startswith("cpython_internals_inspector")
