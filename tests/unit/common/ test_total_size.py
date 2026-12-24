"""Тесты: sys.getsizeof встречается в отчёте inspect 2 и более раз."""

import pytest

from cpython_internals_inspector.formatters.fmt_int import IntFormatter
from cpython_internals_inspector.formatters.fmt_list import ListFormatter
from cpython_internals_inspector.formatters.fmt_tuple import TupleFormatter
from cpython_internals_inspector.formatters.fmt_set import SetFormatter
from cpython_internals_inspector.formatters.fmt_dict import DictFormatter


def _count_getsizeof(report: str) -> int:
    """Сколько раз подстрока 'sys.getsizeof' встречается в отчёте."""
    return report.count("sys.getsizeof")


@pytest.mark.parametrize(
    "obj, formatter_cls",
    [
        (0, IntFormatter),
        (1, IntFormatter),
        (-1, IntFormatter),
        (42, IntFormatter),
        (10**100, IntFormatter),
        ([], ListFormatter),
        ([1, 2, 3], ListFormatter),
        ([1] * 100, ListFormatter),
        ((), TupleFormatter),
        ((1, 2, 3), TupleFormatter),
        (tuple(range(100)), TupleFormatter),
        (set(), SetFormatter),
        ({1, 2, 3}, SetFormatter),
        ({i for i in range(100)}, SetFormatter),
        (frozenset(), SetFormatter),
        (frozenset({1, 2}), SetFormatter),
        ({}, DictFormatter),
        ({"a": 1}, DictFormatter),
        ({i: i for i in range(100)}, DictFormatter),
    ],
)
def test_getsizeof_appears_at_least_twice(obj, formatter_cls):
    report = formatter_cls(obj).inspect()
    count = _count_getsizeof(report)
    assert count >= 2, (
        f"Ожидалось >= 2 вхождений 'sys.getsizeof' в отчёте "
        f"{formatter_cls.__name__} для {type(obj).__name__}, получено {count}"
    )


def test_getsizeof_count_int():
    report = IntFormatter(42).inspect()
    assert _count_getsizeof(report) >= 2


def test_getsizeof_count_list():
    report = ListFormatter([1, 2, 3]).inspect()
    assert _count_getsizeof(report) >= 2


def test_getsizeof_count_tuple():
    report = TupleFormatter((1, 2, 3)).inspect()
    assert _count_getsizeof(report) >= 2


def test_getsizeof_count_set():
    report = SetFormatter({1, 2, 3}).inspect()
    assert _count_getsizeof(report) >= 2


def test_getsizeof_count_dict():
    report = DictFormatter({"a": 1}).inspect()
    assert _count_getsizeof(report) >= 2
