"""Unit-тесты для get_structure (tuple)."""

import pytest
from cpython_internals_inspector import get_structure


def test_get_structure_tuple_returns_dict():
    t = (1, 2, 3)
    result = get_structure(t)
    assert isinstance(result, dict)


def test_get_structure_tuple_has_required_fields():
    t = (1, 2, 3)
    result = get_structure(t)
    for field in (
        "_info_type",
        "_info_type_py",
        "_info_repr",
        "_info_ptr",
        "_info_type__ob_size",
        "_info_ptr__ob_item",
        "_info_type__ob_item",
        "_info_values__ob_item",
        "ob_item",
        "ob_size",
    ):
        assert field in result, f"missing field: {field}"


def test_get_structure_tuple_type_c():
    t = (1, 2)
    result = get_structure(t)
    assert result["_info_type"] == "PyTupleObject *"


def test_get_structure_tuple_type_py():
    t = (1, 2)
    result = get_structure(t)
    assert result["_info_type_py"] == "tuple"


def test_get_structure_tuple_repr():
    t = (1, 2)
    result = get_structure(t)
    assert result["_info_repr"] == "(1, 2)"


def test_get_structure_tuple_ob_size():
    t = (1, 2, 3, 4)
    result = get_structure(t)
    assert result["ob_size"] == 4


def test_get_structure_empty_tuple():
    t = ()
    result = get_structure(t)
    assert result["ob_size"] == 0
    assert result["ob_item"] == []


def test_get_structure_tuple_ob_item_length():
    t = (1, 2, 3)
    result = get_structure(t)
    assert len(result["ob_item"]) == result["ob_size"]


@pytest.mark.parametrize(
    "obj",
    [
        (10, 20, 30),
        ("a", "b"),
        (None,),
        ((1, 2), (3, 4)),
    ],
)
def test_get_structure_tuple_info_values__ob_item(obj):
    result = get_structure(obj)
    assert result["_info_values__ob_item"] == list(obj)
