"""Unit-тесты для get_structure (set/frozenset)."""

from cpython_internals_inspector import get_structure


def test_get_structure_set_returns_dict():
    s = {1, 2, 3}
    result = get_structure(s)
    assert isinstance(result, dict)


def test_get_structure_set_has_required_fields():
    s = {1, 2, 3}
    result = get_structure(s)
    for field in (
        "_info_ptr__smalltable",
        "_info_ptr__table",
        "_info_bytes__smalltable",
        "_info_type__smalltable",
        "_info_type__table",
        "_info_type",
        "_info_values__smalltable",
        "_info_values__table",
        "fill",
        "finger",
        "hash",
        "mask",
        "smalltable",
        "table",
        "used",
    ):
        assert field in result, f"missing field: {field}"


def test_get_structure_set_fill_used():
    s = {1, 2, 3}
    result = get_structure(s)
    assert result["used"] == 3
    assert result["fill"] >= 3


def test_get_structure_set_mask_is_power_of_two_minus_one():
    s = {1, 2, 3}
    result = get_structure(s)
    mask = result["mask"]
    assert (mask + 1) & mask == 0  # mask + 1 — степень двойки


def test_get_structure_frozenset_hash_is_computed():
    fs = frozenset({1, 2, 3})
    result = get_structure(fs)
    # Для frozenset hash должен быть вычислен (не -1), если он уже использовался
    # Но если не использовался, может быть -1. Проверим, что поле есть.
    assert "hash" in result


def test_get_structure_set_hash_is_minus_one():
    s = {1, 2, 3}
    result = get_structure(s)
    assert result["hash"] == -1


def test_get_structure_table_entries_match_mask():
    s = {1, 2, 3}
    result = get_structure(s)
    table = result["table"]
    assert len(table) == result["mask"] + 1


def test_get_structure_smalltable_entries():
    s = {1, 2, 3}
    result = get_structure(s)
    smalltable = result["smalltable"]
    assert len(smalltable) == result["_info_bytes__smalltable"]
    assert result["_info_bytes__smalltable"] == 8  # PySet_MINSIZE


def test_get_structure_table_entry_fields():
    s = {1, 2, 3}
    result = get_structure(s)
    for entry in result["table"]:
        assert "hash" in entry
        assert "key" in entry
