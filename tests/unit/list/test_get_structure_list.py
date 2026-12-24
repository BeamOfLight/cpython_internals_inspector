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
        "_info_ptr__ob_item",
        "_info_ptr",
        "_info_repr",
        "_info_type__allocated",
        "_info_type__ob_item",
        "_info_type__ob_size",
        "_info_type_py",
        "_info_type",
        "allocated",
        "ob_item",
        "ob_size",
    ):
        assert field in result, f"missing field: {field}"


def test_get_structure_list_type_c():
    lst = [1, 2]
    result = get_structure(lst)
    assert result["_info_type"] == "PyListObject *"


def test_get_structure_list_type_py():
    lst = [1, 2]
    result = get_structure(lst)
    assert result["_info_type_py"] == "list"


def test_get_structure_list_repr():
    lst = [1, 2]
    result = get_structure(lst)
    assert result["_info_repr"] == "[1, 2]"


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
    assert result["_info_ptr__ob_item"] is None
    assert result["_info_values__ob_item"] == []


@pytest.mark.parametrize(
    "obj,expected",
    [
        ([10, 20, 30], [10, 20, 30, None]),
        (["a", "b"], ["a", "b"]),
        ([None], [None]),
        ([(1, 2), (3, 4)], [(1, 2), (3, 4)]),
    ],
)
def test_get_structure_tuple_info_values__ob_item(obj, expected):
    result = get_structure(obj)
    assert result["_info_values__ob_item"] == expected
