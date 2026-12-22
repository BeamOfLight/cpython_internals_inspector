"""Unit-тесты для fmt_dict.py."""

import pytest
from prettytable import PrettyTable

from cpython_internals_inspector.formatters import fmt_dict


# ---------------------------------------------------------------------------
# Фикстуры
# ---------------------------------------------------------------------------


@pytest.fixture
def keys_general() -> dict:
    """MaKeys для GENERAL-словаря (PyDictKeyEntry)."""
    return {
        "dk_refcnt": 1,
        "_info_type_dk_refcnt": "Py_ssize_t",
        "dk_log2_size": 3,
        "_info_type_dk_log2_size": "uint8_t",
        "dk_log2_index_bytes": 3,
        "_info_type_dk_log2_index_bytes": "uint8_t",
        "dk_kind": 0,
        "_info_type_dk_kind": "uint8_t",
        "dk_version": 0,
        "_info_type_dk_version": "uint32_t",
        "dk_usable": 5,
        "_info_type_dk_usable": "Py_ssize_t",
        "dk_nentries": 2,
        "_info_type_dk_nentries": "Py_ssize_t",
        "_info_dk_kind": "GENERAL",
        "dk_indices": [0, 1, -1, -1, -1, -1, -1, -1],
        "_info_dk_indices": [
            "0",
            "1",
            "EMPTY",
            "EMPTY",
            "EMPTY",
            "EMPTY",
            "EMPTY",
            "EMPTY",
        ],
        "_info_ptr_dk_indices": 0x1000,
        "_info_type_dk_indices": "char[]",
        "_info_dk_indices_elem_size": 1,
        "_info_dk_indices_elem_type": "int8_t",
        "dk_entries": [
            {"me_hash": 0x1111, "me_key": 0x2000, "me_value": 0x3000},
            {"me_hash": 0x2222, "me_key": 0x2001, "me_value": 0x3001},
        ],
        "_info_values_dk_entries": [
            {"me_key": "a", "me_value": 1},
            {"me_key": "b", "me_value": 2},
        ],
        "_info_item_struct_dk_entries": {
            "_info_type": "PyDictKeyEntry",
            "_info_tsize": 24,
            "_info_type_me_hash": "Py_hash_t",
            "_info_tsize_me_hash": 8,
            "_info_type_me_key": "PyObject *",
            "_info_tsize_me_key": 8,
            "_info_type_me_value": "PyObject *",
            "_info_tsize_me_value": 8,
        },
    }


@pytest.fixture
def keys_unicode() -> dict:
    """MaKeys для UNICODE-словаря (PyDictUnicodeEntry)."""
    return {
        "dk_refcnt": 1,
        "_info_type_dk_refcnt": "Py_ssize_t",
        "dk_log2_size": 3,
        "_info_type_dk_log2_size": "uint8_t",
        "dk_log2_index_bytes": 3,
        "_info_type_dk_log2_index_bytes": "uint8_t",
        "dk_kind": 1,
        "_info_type_dk_kind": "uint8_t",
        "dk_version": 0,
        "_info_type_dk_version": "uint32_t",
        "dk_usable": 5,
        "_info_type_dk_usable": "Py_ssize_t",
        "dk_nentries": 1,
        "_info_type_dk_nentries": "Py_ssize_t",
        "_info_dk_kind": "UNICODE",
        "dk_indices": [0, -1, -1, -1, -1, -1, -1, -1],
        "_info_dk_indices": [
            "0",
            "EMPTY",
            "EMPTY",
            "EMPTY",
            "EMPTY",
            "EMPTY",
            "EMPTY",
            "EMPTY",
        ],
        "_info_ptr_dk_indices": 0x1000,
        "_info_type_dk_indices": "char[]",
        "_info_dk_indices_elem_size": 1,
        "_info_dk_indices_elem_type": "int8_t",
        "dk_entries": [
            {"me_key": 0x2000, "me_value": 0x3000},
        ],
        "_info_values_dk_entries": [
            {"me_key": "x", "me_value": 10},
        ],
        "_info_item_struct_dk_entries": {
            "_info_type": "PyDictUnicodeEntry",
            "_info_tsize": 16,
            "_info_type_me_key": "PyObject *",
            "_info_tsize_me_key": 8,
            "_info_type_me_value": "PyObject *",
            "_info_tsize_me_value": 8,
        },
    }


@pytest.fixture
def structure_general(keys_general) -> dict:
    return {
        "_info_type": "PyDictObject *",
        "_info_type_py": "dict",
        "_info_repr": "{'a': 1, 'b': 2}",
        "_info_ptr": 0x9000,
        "ma_used": 2,
        "_info_type_ma_used": "Py_ssize_t",
        "_info_ptr_ma_keys": 0x5000,
        "_info_type_ma_keys": "PyDictKeysObject *",
        "_info_ptr_ma_values": None,
        "_info_type_ma_values": "PyDictValues *",
        "ma_keys": keys_general,
    }


@pytest.fixture
def structure_split(keys_general) -> dict:
    return {
        "_info_type": "PyDictObject *",
        "_info_type_py": "dict",
        "_info_repr": "{'a': 1, 'b': 2}",
        "_info_ptr": 0x9000,
        "ma_used": 2,
        "_info_type_ma_used": "Py_ssize_t",
        "_info_ptr_ma_keys": 0x5000,
        "_info_type_ma_keys": "PyDictKeysObject *",
        "_info_ptr_ma_values": 0x7000,
        "_info_type_ma_values": "PyDictValues *",
        "ma_keys": keys_general,
        "ma_values": {
            "capacity": 4,
            "_info_type_capacity": "uint8_t",
            "size": 2,
            "_info_type_size": "uint8_t",
            "embedded": 1,
            "_info_type_embedded": "uint8_t",
            "valid": 1,
            "_info_type_valid": "uint8_t",
            "values": [0x1000, 0x2000],
            "_info_values_values": ["a", "b"],
            "_info_ptr_values": 0x7100,
            "_info_type_values": "PyObject *",
        },
    }


# ---------------------------------------------------------------------------
# _getstruct_dict_object_table
# ---------------------------------------------------------------------------


def test_object_table_returns_prettytable(structure_general):
    table = fmt_dict._getstruct_dict_object_table(structure_general)
    assert isinstance(table, PrettyTable)


def test_object_table_contains_fields(structure_general):
    text = str(fmt_dict._getstruct_dict_object_table(structure_general))
    for field in ("ma_used", "ma_keys", "ma_values"):
        assert field in text


def test_object_table_title(structure_general):
    table = fmt_dict._getstruct_dict_object_table(structure_general)
    assert "PyDictObject *object" in str(table)


def test_object_table_uses_ma_keys_ptr(structure_general):
    text = str(fmt_dict._getstruct_dict_object_table(structure_general))
    assert "0x5000" in text


def test_object_table_shows_null_for_ma_values_ptr(structure_general):
    text = str(fmt_dict._getstruct_dict_object_table(structure_general))
    assert "NULL" in text


# ---------------------------------------------------------------------------
# _getstruct_dict_keys_object_table
# ---------------------------------------------------------------------------


def test_keys_object_table_general(structure_general, keys_general):
    table = fmt_dict._getstruct_dict_keys_object_table(structure_general, keys_general)
    text = str(table)
    assert "PyDictKeysObject *ma_keys" in text
    assert "GENERAL" in text


def test_keys_object_table_unicode(keys_unicode):
    structure = {"_info_type_ma_keys": "PyDictKeysObject *", "ma_keys": keys_unicode}
    table = fmt_dict._getstruct_dict_keys_object_table(structure, keys_unicode)
    assert "UNICODE" in str(table)


def test_keys_object_table_split():
    keys = {
        "dk_refcnt": 2,
        "_info_type_dk_refcnt": "Py_ssize_t",
        "dk_log2_size": 6,
        "_info_type_dk_log2_size": "uint8_t",
        "dk_log2_index_bytes": 6,
        "_info_type_dk_log2_index_bytes": "uint8_t",
        "dk_kind": 2,
        "_info_type_dk_kind": "uint8_t",
        "dk_version": 0,
        "_info_type_dk_version": "uint32_t",
        "dk_usable": 25,
        "_info_type_dk_usable": "Py_ssize_t",
        "dk_nentries": 2,
        "_info_type_dk_nentries": "Py_ssize_t",
        "_info_dk_kind": "SPLIT",
        "dk_indices": [],
        "_info_dk_indices": [],
        "_info_ptr_dk_indices": 0x1000,
        "_info_type_dk_indices": "char[]",
        "_info_dk_indices_elem_size": 1,
        "_info_dk_indices_elem_type": "int8_t",
        "dk_entries": [],
        "_info_values_dk_entries": [],
    }
    structure = {"_info_type_ma_keys": "PyDictKeysObject *", "ma_keys": keys}
    assert "SPLIT" in str(fmt_dict._getstruct_dict_keys_object_table(structure, keys))


# ---------------------------------------------------------------------------
# _getstruct_dict_key_indices_table_str
# ---------------------------------------------------------------------------


def test_key_indices_table_basic(keys_general):
    text = fmt_dict._getstruct_dict_key_indices_table_str(keys_general)
    assert "int8_t[]" in text
    assert "dk_indices" in text
    assert "EMPTY" in text
    assert "n" in text
    assert "ix" in text


def test_key_indices_table_uses_labels(keys_general):
    text = fmt_dict._getstruct_dict_key_indices_table_str(keys_general)
    assert "0" in text
    assert "1" in text


def test_key_indices_table_single_element():
    keys = {
        "dk_log2_size": 0,
        "_info_dk_indices": ["0"],
        "_info_dk_indices_elem_type": "int8_t",
    }
    text = fmt_dict._getstruct_dict_key_indices_table_str(keys)
    assert "int8_t[]" in text
    assert "dk_indices" in text


def test_key_indices_table_with_dummy(keys_general):
    keys = dict(keys_general)
    keys["_info_dk_indices"] = [
        "0",
        "EMPTY",
        "DUMMY",
        "EMPTY",
        "EMPTY",
        "EMPTY",
        "EMPTY",
        "EMPTY",
    ]
    text = fmt_dict._getstruct_dict_key_indices_table_str(keys)
    assert "DUMMY" in text


# ---------------------------------------------------------------------------
# _entries_struct_field_names
# ---------------------------------------------------------------------------


def test_entries_struct_field_names_general():
    fields = fmt_dict._entries_struct_field_names(fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY)
    assert fields == ["me_hash", "me_key", "me_value"]


def test_entries_struct_field_names_unicode():
    fields = fmt_dict._entries_struct_field_names(fmt_dict.DK_ENTRIES_ELEM_TYPE_UNICODE)
    assert fields == ["me_key", "me_value"]


def test_entries_struct_field_names_with_incorrect_value():
    with pytest.raises(RuntimeError):
        fmt_dict._entries_struct_field_names("IncorrectValue")


# ---------------------------------------------------------------------------
# _entries_extra_field_names
# ---------------------------------------------------------------------------


def test_entries_extra_field_names_general():
    fields = fmt_dict._entries_extra_field_names(fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY)
    assert fields == ["*me_key", "*me_value"]


def test_entries_extra_field_names_unicode():
    fields = fmt_dict._entries_extra_field_names(fmt_dict.DK_ENTRIES_ELEM_TYPE_UNICODE)
    assert fields == ["*me_key", "*me_value", "hash_from_key"]


def test_entries_extra_field_names_with_incorrect_value():
    with pytest.raises(RuntimeError):
        fmt_dict._entries_extra_field_names("IncorrectValue")


# ---------------------------------------------------------------------------
# _getstruct_dict_key_entries_table
# ---------------------------------------------------------------------------


def test_key_entries_table_general(keys_general):
    text = fmt_dict._getstruct_dict_key_entries_table_str(keys_general)
    assert "PyDictKeyEntry[] dk_entries" in text
    assert "me_hash" in text
    assert "me_key" in text


def test_key_entries_table_unicode(keys_unicode):
    text = fmt_dict._getstruct_dict_key_entries_table_str(keys_unicode)
    assert "PyDictUnicodeEntry[] dk_entries" in text
    assert "hash_from_key" in text


# ---------------------------------------------------------------------------
# _getstruct_dict_values_object_table
# ---------------------------------------------------------------------------


def test_values_object_table(structure_split):
    ma_values = structure_split["ma_values"]
    table = fmt_dict._getstruct_dict_values_object_table(structure_split, ma_values)
    text = str(table)
    assert "PyDictValues *ma_values" in text
    for field in ("capacity", "size", "embedded", "valid", "values"):
        assert field in text


# ---------------------------------------------------------------------------
# _getstruct_dict_values_table_str
# ---------------------------------------------------------------------------


def test_values_table_uses_parallel_lists(structure_split):
    ma_values = structure_split["ma_values"]
    text = fmt_dict._getstruct_dict_values_table_str(ma_values)
    assert "0x1000" in text
    assert "0x2000" in text
    assert "a" in text
    assert "b" in text


def test_values_table_with_none_ptr():
    ma_values = {
        "values": [None],
        "_info_values_values": [None],
        "_info_type_values": "PyObject *",
    }
    text = fmt_dict._getstruct_dict_values_table_str(ma_values)
    assert "NULL" in text


# ---------------------------------------------------------------------------
# inspect_dict
# ---------------------------------------------------------------------------


def test_inspect_dict_general(structure_general):
    out = fmt_dict.inspect_dict(structure_general)
    assert "PyDictObject *object" in out
    assert "PyDictKeysObject *ma_keys" in out
    assert "int8_t[]" in out
    assert "dk_indices" in out
    assert "PyDictKeyEntry[] dk_entries" in out


def test_inspect_dict_split(structure_split):
    out = fmt_dict.inspect_dict(structure_split)
    assert "PyDictValues *ma_values" in out
    assert "PyObject *values" in out


def test_inspect_dict_general_no_values_table(structure_general):
    out = fmt_dict.inspect_dict(structure_general)
    assert "PyDictValues *ma_values" not in out


def test_inspect_dict_empty():
    keys = {
        "dk_refcnt": 1,
        "_info_type_dk_refcnt": "Py_ssize_t",
        "dk_log2_size": 3,
        "_info_type_dk_log2_size": "uint8_t",
        "dk_log2_index_bytes": 3,
        "_info_type_dk_log2_index_bytes": "uint8_t",
        "dk_kind": 1,
        "_info_type_dk_kind": "uint8_t",
        "dk_version": 0,
        "_info_type_dk_version": "uint32_t",
        "dk_usable": 5,
        "_info_type_dk_usable": "Py_ssize_t",
        "dk_nentries": 0,
        "_info_type_dk_nentries": "Py_ssize_t",
        "_info_dk_kind": "UNICODE",
        "dk_indices": [-1] * 8,
        "_info_dk_indices": ["EMPTY"] * 8,
        "_info_ptr_dk_indices": 0x1000,
        "_info_type_dk_indices": "char[]",
        "_info_dk_indices_elem_size": 1,
        "_info_dk_indices_elem_type": "int8_t",
        "dk_entries": [],
        "_info_values_dk_entries": [],
        "_info_item_struct_dk_entries": {
            "_info_type": "PyDictUnicodeEntry",
            "_info_tsize": 16,
            "_info_type_me_key": "PyObject *",
            "_info_tsize_me_key": 8,
            "_info_type_me_value": "PyObject *",
            "_info_tsize_me_value": 8,
        },
    }
    structure = {
        "_info_type": "PyDictObject *",
        "_info_type_py": "dict",
        "_info_repr": "{}",
        "_info_ptr": 0x9000,
        "ma_used": 0,
        "_info_type_ma_used": "Py_ssize_t",
        "_info_ptr_ma_keys": 0x5000,
        "_info_type_ma_keys": "PyDictKeysObject *",
        "_info_ptr_ma_values": None,
        "_info_type_ma_values": "PyDictValues *",
        "ma_keys": keys,
    }
    out = fmt_dict.inspect_dict(structure)
    assert "PyDictObject *object" in out
    assert "PyDictUnicodeEntry[] dk_entries" in out


def test_inspect_dict_sections_count_general(structure_general):
    out = fmt_dict.inspect_dict(structure_general)
    parts = out.split("\n\n")
    # greeting + 5 таблицы (object, ma_keys, dk_indices, PyDictKeyEntry, dk_entries)
    assert len(parts) == 6


def test_inspect_dict_sections_count_split(structure_split):
    out = fmt_dict.inspect_dict(structure_split)
    parts = out.split("\n\n")
    # greeting + 7 таблиц (object, ma_keys, dk_indices, PyDictKeyEntry, dk_entries, ma_values, values)
    assert len(parts) == 8


# ---------------------------------------------------------------------------
# _entry_struct_row
# ---------------------------------------------------------------------------


def test_entry_struct_row_none_general():
    """entry=None -> список пустых строк длины GENERAL-полей."""
    row = fmt_dict._entry_struct_row(None, fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY)
    expected_len = len(
        fmt_dict._entries_struct_field_names(fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY)
    )
    assert len(row) == expected_len
    assert all(cell == "" for cell in row)


def test_entry_struct_row_none_unicode():
    """entry=None -> список пустых строк длины UNICODE-полей."""
    row = fmt_dict._entry_struct_row(None, fmt_dict.DK_ENTRIES_ELEM_TYPE_UNICODE)
    expected_len = len(
        fmt_dict._entries_struct_field_names(fmt_dict.DK_ENTRIES_ELEM_TYPE_UNICODE)
    )
    assert len(row) == expected_len
    assert all(cell == "" for cell in row)


def test_entry_struct_row_general():
    """GENERAL: hash, me_key, me_value в hex."""
    entry = {"me_hash": 0x1111, "me_key": 0x2000, "me_value": 0x3000}
    row = fmt_dict._entry_struct_row(entry, fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY)
    assert row == ["0x1111", "0x2000", "0x3000"]


def test_entry_struct_row_general_none_values():
    """GENERAL с None в me_key/me_value -> NULL."""
    entry = {"me_hash": 0x1111, "me_key": None, "me_value": None}
    row = fmt_dict._entry_struct_row(entry, fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY)
    assert row == ["0x1111", "NULL", "NULL"]


def test_entry_struct_row_general_negative_hash():
    """GENERAL с отрицательным hash -> -0x2."""
    entry = {"me_hash": -2, "me_key": 0x2000, "me_value": 0x3000}
    row = fmt_dict._entry_struct_row(entry, fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY)
    assert row[0] == "-0x2"


def test_entry_struct_row_unicode():
    """UNICODE: только me_key, me_value (без hash)."""
    entry = {"me_key": 0x2000, "me_value": 0x3000}
    row = fmt_dict._entry_struct_row(entry, fmt_dict.DK_ENTRIES_ELEM_TYPE_UNICODE)
    assert row == ["0x2000", "0x3000"]


def test_entry_struct_row_unicode_none_values():
    """UNICODE с None в me_key/me_value -> NULL."""
    entry = {"me_key": None, "me_value": None}
    row = fmt_dict._entry_struct_row(entry, fmt_dict.DK_ENTRIES_ELEM_TYPE_UNICODE)
    assert row == ["NULL", "NULL"]


def test_entry_struct_row_unknown_type():
    """Неизвестный elem_type -> RuntimeError."""
    entry = {"me_key": 0x2000, "me_value": 0x3000}
    with pytest.raises(RuntimeError):
        fmt_dict._entry_struct_row(entry, "IncorrectValue")


def test_entry_struct_row_unknown_type_none_entry():
    """entry=None и неизвестный тип: сначала срабатывает проверка entry is None."""
    with pytest.raises(RuntimeError):
        fmt_dict._entry_struct_row(None, "IncorrectValue")


# ---------------------------------------------------------------------------
# _entry_extra_row
# ---------------------------------------------------------------------------


def test_entry_extra_row_none_general():
    """entry=None -> пустые строки длины GENERAL-extra-полей."""
    row = fmt_dict._entry_extra_row(None, None, fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY)
    expected_len = len(
        fmt_dict._entries_extra_field_names(fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY)
    )
    assert len(row) == expected_len
    assert all(cell == "" for cell in row)


def test_entry_extra_row_none_unicode():
    """entry=None -> пустые строки длины UNICODE-extra-полей."""
    row = fmt_dict._entry_extra_row(None, None, fmt_dict.DK_ENTRIES_ELEM_TYPE_UNICODE)
    expected_len = len(
        fmt_dict._entries_extra_field_names(fmt_dict.DK_ENTRIES_ELEM_TYPE_UNICODE)
    )
    assert len(row) == expected_len
    assert all(cell == "" for cell in row)


def test_entry_extra_row_general():
    """GENERAL: comment_key, comment_value."""
    entry = {"me_hash": 0x1111, "me_key": 0x2000, "me_value": 0x3000}
    value_entry = {"me_key": "a", "me_value": 1}
    row = fmt_dict._entry_extra_row(
        entry, value_entry, fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY
    )
    assert row == ["a", "1"]


def test_entry_extra_row_general_value_entry_none():
    """GENERAL с value_entry=None -> пустые comment_key/comment_value."""
    entry = {"me_hash": 0x1111, "me_key": 0x2000, "me_value": 0x3000}
    row = fmt_dict._entry_extra_row(entry, None, fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY)
    assert row == ["", ""]


def test_entry_extra_row_general_long_values_cut():
    """GENERAL: длинные значения обрезаются через _cut_long_str."""
    entry = {"me_hash": 0x1111, "me_key": 0x2000, "me_value": 0x3000}
    value_entry = {"me_key": "x" * 100, "me_value": "y" * 100}
    row = fmt_dict._entry_extra_row(
        entry, value_entry, fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY
    )
    assert len(row[0]) <= 20
    assert row[0].endswith("...")
    assert len(row[1]) <= 20
    assert row[1].endswith("...")


def test_entry_extra_row_general_non_str_values():
    """GENERAL: нестроковые значения форматируются через repr."""
    entry = {"me_hash": 0x1111, "me_key": 0x2000, "me_value": 0x3000}
    value_entry = {"me_key": (1, 2), "me_value": [3, 4]}
    row = fmt_dict._entry_extra_row(
        entry, value_entry, fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY
    )
    assert row == ["(1, 2)", "[3, 4]"]


def test_entry_extra_row_unicode():
    """UNICODE: *key, *value, hash_from_key."""
    entry = {"me_key": 0x2000, "me_value": 0x3000}
    value_entry = {"me_key": "x", "me_value": 10}
    row = fmt_dict._entry_extra_row(
        entry, value_entry, fmt_dict.DK_ENTRIES_ELEM_TYPE_UNICODE
    )
    assert row[0] == "x"
    assert row[1] == "10"
    assert row[2] == hex(hash("x"))


def test_entry_extra_row_unicode_value_entry_none():
    """UNICODE с value_entry=None -> hash_from_key пустой."""
    entry = {"me_key": 0x2000, "me_value": 0x3000}
    row = fmt_dict._entry_extra_row(entry, None, fmt_dict.DK_ENTRIES_ELEM_TYPE_UNICODE)
    assert row == ["", "", ""]


def test_entry_extra_row_unicode_key_obj_none():
    """UNICODE с value_entry, где me_key=None -> hash_from_key пустой."""
    entry = {"me_key": 0x2000, "me_value": 0x3000}
    value_entry = {"me_key": None, "me_value": None}
    row = fmt_dict._entry_extra_row(
        entry, value_entry, fmt_dict.DK_ENTRIES_ELEM_TYPE_UNICODE
    )
    assert row[0] == "NULL" or row[0] == ""  # зависит от _format_value(None)
    assert row[2] == ""


def test_entry_extra_row_unknown_type():
    """Неизвестный elem_type -> RuntimeError."""
    entry = {"me_key": 0x2000, "me_value": 0x3000}
    value_entry = {"me_key": "x", "me_value": 1}
    with pytest.raises(RuntimeError):
        fmt_dict._entry_extra_row(entry, value_entry, "IncorrectValue")
