"""Unit-тесты для get_structure (list)."""

import pytest

from cpython_internals_inspector import get_structure


def test_get_structure_list_returns_dict():
    lst = [1, 2, 3]
    result = get_structure(lst)
    assert isinstance(result, dict)


def test_get_structure_list_has_required_fields():
    lst = [1, 2, 3]
    result = get_structure(lst)
    for field in (
        "type",
        "type_py",
        "repr",
        "ptr",
        "ob_size",
        "ob_size_type",
        "allocated",
        "allocated_type",
        "ob_item_ptr",
        "ob_item_type",
        "ob_item",
    ):
        assert field in result, f"missing field: {field}"


def test_get_structure_list_type_c():
    lst = [1, 2]
    result = get_structure(lst)
    assert result["type"] == "PyListObject *"


def test_get_structure_list_type_py():
    lst = [1, 2]
    result = get_structure(lst)
    assert result["type_py"] == "list"


def test_get_structure_list_repr():
    lst = [1, 2]
    result = get_structure(lst)
    assert result["repr"] == "[1, 2]"


def test_get_structure_list_ob_size():
    lst = [1, 2, 3, 4]
    result = get_structure(lst)
    assert result["ob_size"] == 4


def test_get_structure_list_allocated_ge_ob_size():
    lst = [1, 2, 3]
    result = get_structure(lst)
    assert result["allocated"] >= result["ob_size"]


def test_get_structure_empty_list():
    lst = []
    result = get_structure(lst)
    assert result["ob_size"] == 0
    assert result["allocated"] == 0
    assert result["ob_item_ptr"] is None
    assert result["ob_item"] == []


def test_get_structure_list_ob_item_length():
    lst = [1, 2, 3]
    result = get_structure(lst)
    # ob_item содержит ob_size элементов (используемых слотов)
    assert len(result["ob_item"]) == result["ob_size"]


def test_get_structure_list_ob_item_entries():
    lst = [10, 20, 30]
    result = get_structure(lst)
    for i, entry in enumerate(result["ob_item"]):
        assert entry["value"] == lst[i]
        assert "ptr" in entry


def test_get_structure_list_ob_item_values():
    lst = ["a", "b"]
    result = get_structure(lst)
    values = [e["value"] for e in result["ob_item"]]
    assert values == ["a", "b"]


def test_get_structure_list_with_none_value():
    lst = [None]
    result = get_structure(lst)
    assert result["ob_item"][0]["value"] is None


def test_get_structure_non_list_raises():
    with pytest.raises(TypeError):
        get_structure(range(3))
