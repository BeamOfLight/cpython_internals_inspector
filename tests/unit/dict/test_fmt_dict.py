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
        "dk_refcnt_type": "Py_ssize_t",
        "dk_log2_size": 3,
        "dk_log2_size_type": "uint8_t",
        "dk_log2_index_bytes": 3,
        "dk_log2_index_bytes_type": "uint8_t",
        "dk_kind": 0,
        "dk_kind_type": "uint8_t",
        "dk_version": 0,
        "dk_version_type": "uint32_t",
        "dk_usable": 5,
        "dk_usable_type": "Py_ssize_t",
        "dk_nentries": 2,
        "dk_nentries_type": "Py_ssize_t",
        "dk_indices": [0, 1, -1, -1, -1, -1, -1, -1],
        "dk_indices_ptr": 0x1000,
        "dk_indices_type": "char[]",
        "dk_indices_elem_size": 1,
        "dk_indices_elem_type": "int8_t",
        "dk_entries_elem_size": 24,
        "dk_entries_elem_type": "PyDictKeyEntry",
        "dk_entries": [
            {
                "hash": 0x1111,
                "me_key": 0x2000,
                "me_value": 0x3000,
                "key": "a",
                "value": 1,
            },
            {
                "hash": 0x2222,
                "me_key": 0x2001,
                "me_value": 0x3001,
                "key": "b",
                "value": 2,
            },
        ],
    }


@pytest.fixture
def keys_unicode() -> dict:
    """MaKeys для UNICODE-словаря (PyDictUnicodeEntry)."""
    return {
        "dk_refcnt": 1,
        "dk_refcnt_type": "Py_ssize_t",
        "dk_log2_size": 3,
        "dk_log2_size_type": "uint8_t",
        "dk_log2_index_bytes": 3,
        "dk_log2_index_bytes_type": "uint8_t",
        "dk_kind": 1,
        "dk_kind_type": "uint8_t",
        "dk_version": 0,
        "dk_version_type": "uint32_t",
        "dk_usable": 5,
        "dk_usable_type": "Py_ssize_t",
        "dk_nentries": 1,
        "dk_nentries_type": "Py_ssize_t",
        "dk_indices": [0, -1, -1, -1, -1, -1, -1, -1],
        "dk_indices_ptr": 0x1000,
        "dk_indices_type": "char[]",
        "dk_indices_elem_size": 1,
        "dk_indices_elem_type": "int8_t",
        "dk_entries_elem_size": 16,
        "dk_entries_elem_type": "PyDictUnicodeEntry",
        "dk_entries": [
            {"me_key": 0x2000, "me_value": 0x3000, "key": "x", "value": 10},
        ],
    }


@pytest.fixture
def structure_general(keys_general) -> dict:
    return {
        "_info_type": "PyDictObject *",
        "_info_type_py": "dict",
        "_info_ptr": 0x6000,
        "_info_repr": "{'a':1, 'b':2}",
        "ma_used": 2,
        "ma_used_type": "Py_ssize_t",
        "ma_keys_ptr": 0x5000,
        "ma_keys_type": "PyDictKeysObject *",
        "ma_values_ptr": None,
        "ma_values_type": "PyDictValues *",
        "ma_keys": keys_general,
    }


# ---------------------------------------------------------------------------
# _kind_to_str
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "kind,expected",
    [
        (0, "GENERAL"),
        (1, "UNICODE"),
        (2, "SPLIT"),
        (99, "UNKNOWN"),
        (-1, "UNKNOWN"),
    ],
)
def test_kind_to_str(kind, expected):
    assert fmt_dict._kind_to_str(kind) == expected


# ---------------------------------------------------------------------------
# _format_index_slot
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "val,expected",
    [
        (fmt_dict.DKIX_EMPTY, "EMPTY"),
        (fmt_dict.DKIX_DUMMY, "DUMMY"),
        (0, "0"),
        (5, "5"),
    ],
)
def test_format_index_slot(val, expected):
    assert fmt_dict._format_index_slot(val) == expected


# ---------------------------------------------------------------------------
# _getstruct_dict_object_table
# ---------------------------------------------------------------------------


def test_getstruct_dict_object_table(structure_general):
    table = fmt_dict._getstruct_dict_object_table(structure_general)
    assert isinstance(table, PrettyTable)
    text = str(table)
    assert "PyDictObject *object" in text
    for field in ("ma_used", "ma_keys", "ma_values"):
        assert field in text


# ---------------------------------------------------------------------------
# _getstruct_dict_keys_object_table
# ---------------------------------------------------------------------------


def test_keys_object_table_general(structure_general, keys_general):
    table = fmt_dict._getstruct_dict_keys_object_table(structure_general, keys_general)
    text = str(table)
    assert "PyDictKeysObject *ma_keys" in text
    assert "GENERAL" in text
    assert "Size = 8" in text


def test_keys_object_table_unicode(keys_unicode):
    structure = {"ma_keys_type": "PyDictKeysObject *", "ma_keys": keys_unicode}
    table = fmt_dict._getstruct_dict_keys_object_table(structure, keys_unicode)
    text = str(table)
    assert "UNICODE" in text


def test_keys_object_table_split():
    keys = {
        "dk_refcnt": 2,
        "dk_refcnt_type": "Py_ssize_t",
        "dk_log2_size": 6,
        "dk_log2_size_type": "uint8_t",
        "dk_log2_index_bytes": 6,
        "dk_log2_index_bytes_type": "uint8_t",
        "dk_kind": 2,
        "dk_kind_type": "uint8_t",
        "dk_version": 0,
        "dk_version_type": "uint32_t",
        "dk_usable": 25,
        "dk_usable_type": "Py_ssize_t",
        "dk_nentries": 2,
        "dk_nentries_type": "Py_ssize_t",
        "dk_indices": [],
        "dk_indices_type": "char[]",
        "dk_indices_elem_size": 1,
        "dk_indices_elem_type": "int8_t",
        "dk_entries_elem_size": 16,
        "dk_entries_elem_type": "PyDictUnicodeEntry",
        "dk_entries": [],
    }
    structure = {"ma_keys_type": "PyDictKeysObject *", "ma_keys": keys}
    table = fmt_dict._getstruct_dict_keys_object_table(structure, keys)
    assert "SPLIT" in str(table)


# ---------------------------------------------------------------------------
# _getstruct_dict_key_indices_table
# ---------------------------------------------------------------------------


def test_key_indices_table_basic(keys_general):
    table = fmt_dict._getstruct_dict_key_indices_table(keys_general)
    text = str(table)
    assert "int8_t[] dk_indices" in text
    assert "EMPTY" in text
    assert "n_0" in text
    assert "slot_0" in text


def test_key_indices_table_single_element():
    keys = {
        "dk_log2_size": 0,
        "dk_indices": [0],
        "dk_indices_elem_type": "int8_t",
    }
    table = fmt_dict._getstruct_dict_key_indices_table(keys)
    assert "int8_t[] dk_indices" in str(table)


def test_key_indices_table_with_dummy(keys_general):
    keys = dict(keys_general)
    keys["dk_indices"] = [0, -1, -2, -1, -1, -1, -1, -1]
    table = fmt_dict._getstruct_dict_key_indices_table(keys)
    assert "DUMMY" in str(table)


# ---------------------------------------------------------------------------
# _entries_field_names
# ---------------------------------------------------------------------------


def test_entries_field_names_general():
    fields = fmt_dict._entries_field_names(fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY)
    assert fields == ["n", "hash", "me_key", "me_value", "comment_key", "comment_value"]


def test_entries_field_names_unicode():
    fields = fmt_dict._entries_field_names(fmt_dict.DK_ENTRIES_ELEM_TYPE_UNICODE)
    assert fields == [
        "n",
        "me_key",
        "me_value",
        "comment_key",
        "comment_value",
        "comment_hash",
    ]


def test_entries_field_names_with_incorrect_value():
    with pytest.raises(RuntimeError):
        fmt_dict._entries_field_names("IncorrectValue")


# ---------------------------------------------------------------------------
# _entry_row
# ---------------------------------------------------------------------------


def test_entry_row_general():
    entry = {
        "hash": 0x1111,
        "me_key": 0x2000,
        "me_value": 0x3000,
        "key": "a",
        "value": 1,
    }
    row = fmt_dict._entry_row(0, entry, fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY)
    assert row[0] == 0
    assert row[1] == "0x1111"
    assert row[2] == "0x2000"
    assert row[3] == "0x3000"
    assert row[4] == "a"
    assert row[5] == "1"


def test_entry_row_general_none_values():
    entry = {"hash": 0, "me_key": None, "me_value": None, "key": None, "value": None}
    row = fmt_dict._entry_row(1, entry, fmt_dict.DK_ENTRIES_ELEM_TYPE_KEY)
    assert row[0] == 1
    assert row[1] == "0x0"
    assert row[2] == "NULL"
    assert row[3] == "NULL"
    assert row[4] == ""
    assert row[5] == ""


def test_entry_row_unicode():
    entry = {"me_key": 0x2000, "me_value": 0x3000, "key": "x", "value": 10}
    row = fmt_dict._entry_row(0, entry, fmt_dict.DK_ENTRIES_ELEM_TYPE_UNICODE)
    assert row[0] == 0
    assert row[1] == "0x2000"
    assert row[2] == "0x3000"
    assert row[3] == "x"
    assert row[4] == "10"
    assert row[5].startswith("0x")


def test_entry_row_with_incorrect_value():
    with pytest.raises(RuntimeError):
        fmt_dict._entry_row(1, {}, "IncorrectValue")


# ---------------------------------------------------------------------------
# _getstruct_dict_key_entries_table
# ---------------------------------------------------------------------------


def test_key_entries_table_general(keys_general):
    table = fmt_dict._getstruct_dict_key_entries_table(keys_general)
    text = str(table)
    assert "PyDictKeyEntry[] dk_entries" in text
    assert "hash" in text
    assert "me_key" in text


def test_key_entries_table_unicode(keys_unicode):
    table = fmt_dict._getstruct_dict_key_entries_table(keys_unicode)
    text = str(table)
    assert "PyDictUnicodeEntry[] dk_entries" in text
    assert "comment_hash" in text


def test_key_entries_table_with_empty_slot(keys_general):
    keys = dict(keys_general)
    keys["dk_entries"] = [
        {"hash": 0, "me_key": None, "me_value": None, "key": None, "value": None},
    ]
    table = fmt_dict._getstruct_dict_key_entries_table(keys)
    assert "PyDictKeyEntry[] dk_entries" in str(table)


# ---------------------------------------------------------------------------
# _getstruct_dict_values_object_table
# ---------------------------------------------------------------------------


def test_values_object_table():
    structure = {"ma_values_type": "PyDictValues *"}
    ma_values = {
        "capacity": 8,
        "capacity_type": "uint8_t",
        "size": 2,
        "size_type": "uint8_t",
        "embedded": 1,
        "embedded_type": "uint8_t",
        "valid": 1,
        "valid_type": "uint8_t",
        "values": [],
        "values_ptr": 0x7000,
        "values_type": "PyObject *",
    }
    table = fmt_dict._getstruct_dict_values_object_table(structure, ma_values)
    text = str(table)
    assert "PyDictValues *ma_values" in text
    for field in ("capacity", "size", "embedded", "valid", "values"):
        assert field in text


# ---------------------------------------------------------------------------
# _getstruct_dict_values_table
# ---------------------------------------------------------------------------


def test_values_table_uses_size_when_available():
    ma_values = {
        "size": 2,
        "values": [
            {"ptr": 0x1000, "value": "a"},
            {"ptr": 0x2000, "value": "b"},
            {"ptr": None, "value": None},
        ],
        "values_type": "PyObject *",
    }
    text = str(fmt_dict._getstruct_dict_values_table(ma_values, dk_nentries=3))
    assert "0x1000" in text
    assert "0x2000" in text
    assert "0x0" not in text


def test_values_table_uses_nentries_without_size():
    ma_values = {
        "values": [
            {"ptr": 0x1000, "value": "a"},
            {"ptr": 0x2000, "value": "b"},
        ],
        "values_type": "PyObject *",
    }
    text = str(fmt_dict._getstruct_dict_values_table(ma_values, dk_nentries=2))
    assert "0x1000" in text
    assert "0x2000" in text


def test_values_table_with_none_ptr():
    ma_values = {
        "size": 1,
        "values": [{"ptr": None, "value": None}],
        "values_type": "PyObject *",
    }
    text = str(fmt_dict._getstruct_dict_values_table(ma_values, dk_nentries=1))
    assert "NULL" in text


# ---------------------------------------------------------------------------
# inspect_dict
# ---------------------------------------------------------------------------


def test_inspect_dict_general(structure_general):
    out = fmt_dict.inspect_dict(structure_general)
    assert "type: dict" in out
    assert "PyDictObject *object" in out
    assert "PyDictKeysObject *ma_keys" in out
    assert "int8_t[] dk_indices" in out
    assert "PyDictKeyEntry[] dk_entries" in out


def test_inspect_dict_split(structure_general):
    structure = dict(structure_general)
    structure["ma_values"] = {
        "capacity": 4,
        "capacity_type": "uint8_t",
        "size": 2,
        "size_type": "uint8_t",
        "embedded": 1,
        "embedded_type": "uint8_t",
        "valid": 1,
        "valid_type": "uint8_t",
        "values": [
            {"ptr": 0x1000, "value": "a"},
            {"ptr": 0x2000, "value": "b"},
        ],
        "values_ptr": 0x7000,
        "values_type": "PyObject *",
    }
    out = fmt_dict.inspect_dict(structure)
    assert "PyDictValues *ma_values" in out
    assert "PyObject *values" in out


def test_inspect_dict_empty(keys_general):
    keys = dict(keys_general)
    keys["dk_entries"] = []
    keys["dk_nentries"] = 0
    keys["dk_indices"] = [-1] * 8
    structure = {
        "_info_ptr": 0x6000,
        "_info_repr": "{}",
        "_info_type": "PyDictObject *",
        "_info_type_py": "dict",
        "ma_used": 0,
        "ma_used_type": "Py_ssize_t",
        "ma_keys_ptr": 0x5000,
        "ma_keys_type": "PyDictKeysObject *",
        "ma_values_ptr": None,
        "ma_values_type": "PyDictValues *",
        "ma_keys": keys,
    }
    out = fmt_dict.inspect_dict(structure)
    assert "type: dict" in out
    assert "PyDictKeyEntry[] dk_entries" in out


def test_inspect_dict_sections_count(structure_general):
    out = fmt_dict.inspect_dict(structure_general)
    parts = out.split("\n\n")
    # greeting + 4 таблицы (object, ma_keys, dk_indices, dk_entries)
    assert len(parts) == 5
