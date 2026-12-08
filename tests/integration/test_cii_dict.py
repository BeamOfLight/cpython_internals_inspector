"""Интеграционные тесты (dict)."""

import pytest
from cpython_internals_inspector import inspect, show, compare


# ---------------------------------------------------------------------------
# Базовые сценарии
# ---------------------------------------------------------------------------


def test_inspect_dict_returns_str():
    d = {"a": 1}
    out = inspect(d)
    assert isinstance(out, str)
    assert out


def test_inspect_dict_greeting():
    d = {"a": 1}
    out = inspect(d)
    assert out.startswith("type: dict")


def test_inspect_dict_contains_sections():
    d = {"a": 1, "b": 2}
    out = inspect(d)
    assert "PyDictObject *object" in out
    assert "PyDictKeysObject *ma_keys" in out
    assert "dk_indices" in out
    assert "dk_entries" in out


def test_inspect_empty_dict():
    out = inspect({})
    assert "type: dict" in out
    assert "PyDictObject *object" in out


def test_inspect_dict_with_int_keys():
    d = {1: "one", 2: "two"}
    out = inspect(d)
    assert "GENERAL" in out
    assert "PyDictKeyEntry" in out


def test_inspect_dict_with_str_keys():
    d = {"a": 1, "b": 2}
    out = inspect(d)
    assert "UNICODE" in out
    assert "PyDictUnicodeEntry" in out


def test_inspect_dict_after_deletion():
    d = {"a": 1, "b": 2, "c": 3}
    del d["b"]
    out = inspect(d)
    assert "DUMMY" in out


def test_inspect_split_dict():
    class MyClass:
        def __init__(self):
            self.a = 1
            self.b = 2

    obj = MyClass()
    out = inspect(obj.__dict__)
    assert "SPLIT" in out


# ---------------------------------------------------------------------------
# Жизненный цикл
# ---------------------------------------------------------------------------


def test_integration_dict_lifecycle():
    d = {}
    out_empty = inspect(d)
    assert "type: dict" in out_empty

    d["a"] = 1
    out_one = inspect(d)
    assert "a" in out_one

    d["b"] = 2
    d["c"] = 3
    out_three = inspect(d)
    assert "a" in out_three
    assert "b" in out_three
    assert "c" in out_three

    del d["b"]
    out_after_del = inspect(d)
    assert "a" in out_after_del
    assert "c" in out_after_del


def test_integration_dict_resize():
    d = {f"key_{i}": f"val_{i}" for i in range(100)}
    out = inspect(d)
    assert "PyDictObject *object" in out
    assert "key_100" not in out
    assert "key_99" in out


def test_integration_dict_unicode_to_general():
    d = {"a": 1}
    out_unicode = inspect(d)
    assert "UNICODE" in out_unicode

    d[42] = "answer"
    out_general = inspect(d)
    assert "GENERAL" in out_general


def test_integration_dict_with_mixed_types():
    d = {1: "int", "a": "str", 3.14: "float", (1, 2): "tuple"}
    out = inspect(d)
    assert "PyDictObject *object" in out


def test_show_with_dict():
    show({})


def test_compare_empty_dicts():
    compare({}, {})


def test_compare():
    compare({1: 1}, {1: 1, 2: 2})


def test_compare_incorrect_input():
    with pytest.raises(TypeError):
        compare({1: 1}, 1)
