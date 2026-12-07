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
        "type",
        "type_py",
        "repr",
        "ptr",
        "ob_size",
        "ob_size_type",
        "ob_item_ptr",
        "ob_item_type",
        "ob_item",
    ):
        assert field in result, f"missing field: {field}"


def test_get_structure_tuple_type_c():
    t = (1, 2)
    result = get_structure(t)
    assert result["type"] == "PyTupleObject *"


def test_get_structure_tuple_type_py():
    t = (1, 2)
    result = get_structure(t)
    assert result["type_py"] == "tuple"


def test_get_structure_tuple_repr():
    t = (1, 2)
    result = get_structure(t)
    assert result["repr"] == "(1, 2)"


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


def test_get_structure_tuple_ob_item_entries():
    t = (10, 20, 30)
    result = get_structure(t)
    for i, entry in enumerate(result["ob_item"]):
        assert entry["idx"] == i
        assert entry["value"] == t[i]
        assert "ptr" in entry


def test_get_structure_tuple_ob_item_values():
    t = ("a", "b")
    result = get_structure(t)
    values = [e["value"] for e in result["ob_item"]]
    assert values == ["a", "b"]


def test_get_structure_tuple_with_none_value():
    t = (None,)
    result = get_structure(t)
    assert result["ob_item"][0]["value"] is None


def test_get_structure_tuple_with_nested_tuple():
    t = ((1, 2), (3, 4))
    result = get_structure(t)
    assert result["ob_item"][0]["value"] == (1, 2)
    assert result["ob_item"][1]["value"] == (3, 4)


def test_get_structure_non_tuple_raises():
    with pytest.raises(TypeError):
        get_structure(range(3))
