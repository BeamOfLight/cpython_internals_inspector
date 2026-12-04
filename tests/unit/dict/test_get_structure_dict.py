"""Unit-тесты для get_structure (dict)."""

import pytest

from cpython_internals_inspector import get_structure


# ---------------------------------------------------------------------------
# Базовые проверки
# ---------------------------------------------------------------------------


def test_get_structure_returns_dict():
    d = {"a": 1, "b": 2}
    result = get_structure(d)
    assert isinstance(result, dict)


def test_get_structure_has_required_fields():
    d = {"a": 1}
    result = get_structure(d)
    for field in (
        "type",
        "ma_used",
        "ma_used_type",
        "ma_keys_ptr",
        "ma_keys_type",
        "ma_values_ptr",
        "ma_values_type",
        "ma_keys",
    ):
        assert field in result, f"missing field: {field}"


def test_get_structure_type_is_pydictobject():
    d = {"a": 1}
    result = get_structure(d)
    assert result["type"] == "PyDictObject *"


def test_get_structure_ma_used():
    d = {"a": 1, "b": 2, "c": 3}
    result = get_structure(d)
    assert result["ma_used"] == 3


def test_get_structure_empty_dict():
    d = {}
    result = get_structure(d)
    assert result["ma_used"] == 0
    assert result["ma_keys"]["dk_nentries"] == 0


def test_get_structure_ma_keys_has_required_fields():
    d = {"a": 1}
    result = get_structure(d)
    keys = result["ma_keys"]
    for field in (
        "dk_refcnt",
        "dk_log2_size",
        "dk_log2_index_bytes",
        "dk_kind",
        "dk_version",
        "dk_usable",
        "dk_nentries",
        "dk_indices",
        "dk_indices_elem_type",
        "dk_indices_elem_size",
        "dk_entries",
        "dk_entries_elem_type",
        "dk_entries_elem_size",
    ):
        assert field in keys, f"missing field: {field}"


def test_get_structure_dk_kind_unicode():
    d = {"a": 1, "b": 2}
    result = get_structure(d)
    assert result["ma_keys"]["dk_kind"] == 1  # UNICODE


def test_get_structure_dk_kind_general():
    d = {1: 1, 2: 2}
    result = get_structure(d)
    assert result["ma_keys"]["dk_kind"] == 0  # GENERAL


def test_get_structure_dk_entries_general_has_hash():
    d = {1: 1}
    result = get_structure(d)
    entries = result["ma_keys"]["dk_entries"]
    assert len(entries) == 1
    assert "hash" in entries[0]


def test_get_structure_dk_entries_unicode_no_hash():
    d = {"a": 1}
    result = get_structure(d)
    entries = result["ma_keys"]["dk_entries"]
    assert len(entries) == 1
    assert "hash" not in entries[0]


def test_get_structure_dk_entries_values():
    d = {"a": 1, "b": 2}
    result = get_structure(d)
    entries = result["ma_keys"]["dk_entries"]
    keys = [e["key"] for e in entries]
    values = [e["value"] for e in entries]
    assert keys == ["a", "b"]
    assert values == [1, 2]


def test_get_structure_dk_indices_length():
    d = {"a": 1}
    result = get_structure(d)
    keys = result["ma_keys"]
    dk_size = 1 << keys["dk_log2_size"]
    assert len(keys["dk_indices"]) == dk_size


def test_get_structure_ma_values_is_none_for_combined():
    d = {"a": 1}
    result = get_structure(d)
    # Для combined-словаря ma_values_ptr == None
    assert result["ma_values_ptr"] is None


def test_get_structure_non_dict_raises():
    with pytest.raises(TypeError):
        get_structure([1, 2, 3])


def test_get_structure_split_dict():
    class MyClass:
        def __init__(self):
            self.a = 1
            self.b = 2

    obj = MyClass()
    result = get_structure(obj.__dict__)
    assert result["ma_keys"]["dk_kind"] == 2  # SPLIT


def test_get_structure_after_deletion_has_dummy():
    d = {"a": 1, "b": 2, "c": 3}
    del d["b"]
    result = get_structure(d)
    indices = result["ma_keys"]["dk_indices"]
    assert -2 in indices  # DKIX_DUMMY
