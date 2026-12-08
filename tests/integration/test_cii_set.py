"""Интеграционные тесты (set)."""

import pytest
from cpython_internals_inspector import inspect, show, compare


def test_integration_set_lifecycle():
    s = set()
    out_empty = inspect(s)
    assert "type: set" in out_empty

    s.add(1)
    out_one = inspect(s)
    assert "1" in out_one

    s.add(2)
    s.add(3)
    out_three = inspect(s)
    assert "1" in out_three
    assert "2" in out_three
    assert "3" in out_three

    s.discard(2)
    out_after_del = inspect(s)
    assert "1" in out_after_del
    assert "3" in out_after_del


def test_integration_set_vs_frozenset():
    s = {1, 2, 3}
    fs = frozenset({1, 2, 3})
    out_set = inspect(s)
    out_fs = inspect(fs)
    assert "set" in out_set
    assert "frozenset" in out_fs


def test_integration_large_set_resize():
    s = set((f"cat_{i}" for i in range(100)))
    out = inspect(s)
    assert "cat_100" not in out  # 100 не в set
    assert "cat_99" in out
    assert "PySetObject *object" in out


def test_integration_set_with_mixed_types():
    s = {1, "a", 3.14, (1, 2)}
    out = inspect(s)
    assert "1" in out
    assert "a" in out
    assert "3.14" in out


def test_integration_frozenset_hash_cached():
    fs = frozenset({1, 2, 3})
    _ = hash(fs)  # принудительно вычисляем хэш
    out = inspect(fs)
    assert "PySetObject *object" in out


def test_show_with_set():
    show(set())


def test_compare_empty_sets():
    compare(set(), set())


def test_compare_with_set():
    compare(set("a"), set("abc"))


def test_compare_incorrect_input_with_set():
    with pytest.raises(TypeError):
        compare(set([1]), [1])


def test_compare_empty_frozensets():
    compare(frozenset(), frozenset())


def test_compare_with_frozenset():
    compare(frozenset("a"), frozenset("abc"))


def test_compare_incorrect_input_with_frozenset():
    with pytest.raises(TypeError):
        compare(set("a"), frozenset("abc"))
