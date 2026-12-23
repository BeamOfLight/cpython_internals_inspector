"""Unit-тесты для fmt_int.py."""

import sys

import pytest
from prettytable import PrettyTable

from cpython_internals_inspector.formatters import fmt_int
from cpython_internals_inspector.formatters.fmt_int import IntFormatter


# ---------------------------------------------------------------------------
# Фикстуры (структуры — для тестов вспомогательных функций)
# ---------------------------------------------------------------------------


@pytest.fixture
def structure_int_311() -> dict:
    """IntStructure для Python 3.11 (legacy layout с ob_size)."""
    return {
        "_info_bits_per_digit": 30,
        "_info_digit_size": 4,
        "_info_layout": "legacy (ob_size + ob_digit)",
        "_info_ndigits": 1,
        "_info_ptr_ob_digit": 0xA000,
        "_info_ptr": 0x9000,
        "_info_repr": "42",
        "_info_sign": 0,
        "_info_type_ob_digit": "digit *",
        "_info_type_ob_size": "Py_ssize_t",
        "_info_type_py": "int",
        "_info_type": "PyLongObject *",
        "ob_digit": [42],
        "ob_size": 1,
    }


@pytest.fixture
def structure_int_312() -> dict:
    """IntStructure для Python 3.12+ (compact layout с lv_tag)."""
    return {
        "_info_bits_per_digit": 30,
        "_info_digit_size": 4,
        "_info_layout": "compact (_PyLongValue with lv_tag)",
        "_info_lv_tag_digit_count": 1,
        "_info_lv_tag_sign_bits": 0,
        "_info_ndigits": 1,
        "_info_ptr_ob_digit": 0xA000,
        "_info_ptr": 0x9000,
        "_info_repr": "42",
        "_info_sign": 0,
        "_info_type_lv_tag": "uintptr_t",
        "_info_type_ob_digit": "digit *",
        "_info_type_py": "int",
        "_info_type": "PyLongObject *",
        "lv_tag": 8,
        "ob_digit": [42],
    }


@pytest.fixture
def structure_zero() -> dict:
    """IntStructure для нуля (одна цифра 0)."""
    return {
        "_info_bits_per_digit": 30,
        "_info_digit_size": 4,
        "_info_layout": "compact (_PyLongValue with lv_tag)",
        "_info_lv_tag_digit_count": 0,
        "_info_lv_tag_sign_bits": 1,
        "_info_ndigits": 0,
        "_info_ptr_ob_digit": 0xA000,
        "_info_ptr": 0x9000,
        "_info_repr": "0",
        "_info_sign": 1,
        "_info_type_lv_tag": "uintptr_t",
        "_info_type_ob_digit": "digit *",
        "_info_type_py": "int",
        "_info_type": "PyLongObject *",
        "lv_tag": 1,
        "ob_digit": [0],
    }


# ---------------------------------------------------------------------------
# _get_int_object_table
# ---------------------------------------------------------------------------


def test_get_int_object_table_returns_prettytable(structure_int_312):
    table = fmt_int._get_int_object_table(structure_int_312)
    assert isinstance(table, PrettyTable)


def test_get_int_object_table_contains_common_fields(structure_int_312):
    text = str(fmt_int._get_int_object_table(structure_int_312))
    assert "ob_digit" in text


def test_get_int_object_table_title(structure_int_312):
    table = fmt_int._get_int_object_table(structure_int_312)
    assert "PyLongObject *object" in str(table)


def test_get_int_object_table_311_has_ob_size(structure_int_311):
    text = str(fmt_int._get_int_object_table(structure_int_311))
    assert "ob_size" in text
    assert "legacy" in text


def test_get_int_object_table_311_no_lv_tag(structure_int_311):
    text = str(fmt_int._get_int_object_table(structure_int_311))
    assert "lv_tag" not in text


def test_get_int_object_table_312_has_lv_tag(structure_int_312):
    text = str(fmt_int._get_int_object_table(structure_int_312))
    assert "lv_tag" in text
    assert "compact" in text


def test_get_int_object_table_312_no_ob_size(structure_int_312):
    text = str(fmt_int._get_int_object_table(structure_int_312))
    assert "ob_size" not in text


def test_get_int_object_table_uses_ob_digit_ptr(structure_int_312):
    text = str(fmt_int._get_int_object_table(structure_int_312))
    assert "0xa000" in text


def test_get_int_object_table_comments_disabled(structure_int_312):
    text = str(fmt_int._get_int_object_table(structure_int_312, show_comments=False))
    # Без комментариев слово "layout" не должно появляться из комментариев,
    # но может встречаться как значение поля _info_layout — поэтому проверяем
    # только отсутствие длинного комментария.
    assert "Compact representation" not in text


# ---------------------------------------------------------------------------
# _get_int_digits_table_str
# ---------------------------------------------------------------------------


def test_get_int_digits_table_str_returns_str(structure_int_312):
    text = fmt_int._get_int_digits_table_str(structure_int_312)
    assert isinstance(text, str)


def test_get_int_digits_table_str_title(structure_int_312):
    text = fmt_int._get_int_digits_table_str(structure_int_312)
    assert "digit *ob_digit" in text


def test_get_int_digits_table_str_contains_digit(structure_int_312):
    text = fmt_int._get_int_digits_table_str(structure_int_312)
    assert "42" in text


def test_get_int_digits_table_str_zero(structure_zero):
    text = fmt_int._get_int_digits_table_str(structure_zero)
    assert "0" in text


# ---------------------------------------------------------------------------
# IntFormatter / inspect
# ---------------------------------------------------------------------------


def test_inspect_int_returns_str():
    out = IntFormatter(42).inspect()
    assert isinstance(out, str)
    assert out


def test_inspect_int_contains_greeting():
    out = IntFormatter(42).inspect()
    assert out.startswith("type: int")


def test_inspect_int_contains_object_table():
    out = IntFormatter(42).inspect()
    assert "PyLongObject *object" in out


def test_inspect_int_contains_digits_table():
    out = IntFormatter(42).inspect()
    assert "digit *ob_digit" in out


def test_inspect_int_sections_count():
    out = IntFormatter(42).inspect()
    parts = out.split("\n\n")
    # greeting + object table + digits table = 3 части
    assert len(parts) == 3


def test_inspect_int_zero():
    out = IntFormatter(0).inspect()
    assert "type: int" in out
    assert "PyLongObject *object" in out


def test_inspect_int_negative():
    out = IntFormatter(-42).inspect()
    assert "type: int" in out
    assert "PyLongObject *object" in out


def test_inspect_int_large():
    out = IntFormatter(10**100).inspect()
    assert "type: int" in out
    assert "digit *ob_digit" in out


@pytest.mark.skipif(
    sys.version_info < (3, 12),
    reason="compact layout (lv_tag) появился в Python 3.12+",
)
def test_inspect_int_312_layout():
    out = IntFormatter(42).inspect()
    assert "compact" in out
    assert "lv_tag" in out


@pytest.mark.skipif(
    sys.version_info >= (3, 12),
    reason="legacy layout (ob_size) только в Python < 3.12",
)
def test_inspect_int_311_layout():
    out = IntFormatter(42).inspect()
    assert "legacy" in out
    assert "ob_size" in out


def test_formatter_rejects_non_int():
    with pytest.raises(TypeError):
        IntFormatter("42")


def test_formatter_rejects_bool():
    """bool — подкласс int, но IntFormatter._target_type = int, так что проходит.

    Этот тест фиксирует текущее поведение. Если bool должен отвергаться —
    нужно ужесточить проверку в BaseFormatter/IntFormatter.
    """
    out = IntFormatter(True).inspect()
    assert isinstance(out, str)
