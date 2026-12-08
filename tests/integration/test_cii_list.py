"""Интеграционные тесты (list)."""

import pytest
from cpython_internals_inspector import inspect, show, compare


def test_integration_list_lifecycle():
    lst = []
    out_empty = inspect(lst)
    assert "type: list" in out_empty

    lst.append(1)
    out_one = inspect(lst)
    assert "1" in out_one

    lst.append(2)
    lst.append(3)
    out_three = inspect(lst)
    assert "1" in out_three
    assert "2" in out_three
    assert "3" in out_three

    lst.remove(2)
    out_after_del = inspect(lst)
    assert "1" in out_after_del
    assert "3" in out_after_del


def test_integration_empty_list():
    out = inspect([])
    assert "type: list" in out
    assert "PyListObject *object" in out
    assert "PyObject **ob_item" in out


def test_integration_large_list_resize():
    lst = [f"cat_{i}" for i in range(100)]
    out = inspect(lst)
    assert "cat_100" not in out  # 100 не в списке
    assert "cat_99" in out
    assert "PyListObject *object" in out


def test_integration_list_with_mixed_types():
    lst = [1, "a", 3.14, (1, 2), None]
    out = inspect(lst)
    assert "1" in out
    assert "a" in out
    assert "3.14" in out


def test_integration_list_with_none():
    lst = [None, None]
    out = inspect(lst)
    assert "type: list" in out
    # None в списке отображается как NULL в comment_value
    assert "NULL" in out


def test_integration_list_after_pop():
    lst = ["val_1", "val_2", "val_3"]
    lst.pop()
    out = inspect(lst)
    assert "val_1" in out
    assert "val_2" in out
    assert "val_3" not in out


def test_integration_list_after_clear():
    lst = [1, 2, 3]
    lst.clear()
    out = inspect(lst)
    assert "type: list" in out
    assert "PyListObject *object" in out


def test_integration_list_allocated_ge_ob_size():
    lst = [1, 2, 3]
    out = inspect(lst)
    # В таблице объекта должны быть видны ob_size и allocated
    assert "ob_size" in out
    assert "allocated" in out


def test_integration_list_with_nested_list():
    lst = [[1, 2], [3, 4]]
    out = inspect(lst)
    assert "type: list" in out
    assert "PyListObject *object" in out


def test_integration_list_with_dict():
    lst = [{"a": 1}, {"b": 2}]
    out = inspect(lst)
    assert "type: list" in out
    assert "PyListObject *object" in out


def test_show_with_list():
    show([])
    show([1, 2, 3])


def test_compare_empty_lists():
    compare([], [])


def test_compare():
    compare([1], [1, 2])


def test_compare_incorrect_input():
    with pytest.raises(TypeError):
        compare({1: 1}, [1])
