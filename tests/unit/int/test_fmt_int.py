"""Unit-тесты для fmt_int.py."""

import pytest
from prettytable import PrettyTable

from cpython_internals_inspector.formatters import fmt_int


# ---------------------------------------------------------------------------
# Фикстуры
# ---------------------------------------------------------------------------


@pytest.fixture
def structure_int_311() -> dict:
    """IntStructure для Python 3.11 (legacy layout с ob_size)."""
    return {
        "_info_type": "PyLongObject *",
        "_info_type_py": "int",
        "_info_repr": "42",
        "_info_ptr": 0x9000,
        "ndigits": 1,
        "sign": 0,
        "digit_size": 4,
        "bits_per_digit": 30,
        "ob_digit_ptr": 0xA000,
        "ob_digit_type": "digit *",
        "ob_digit": [{"idx": 0, "digit": 42}],
        "layout": "legacy (ob_size + ob_digit)",
        "ob_size": 1,
        "ob_size_type": "Py_ssize_t",
    }


@pytest.fixture
def structure_int_312() -> dict:
    """IntStructure для Python 3.12+ (compact layout с lv_tag)."""
    return {
        "_info_type": "PyLongObject *",
        "_info_type_py": "int",
        "_info_repr": "42",
        "_info_ptr": 0x9000,
        "ndigits": 1,
        "sign": 0,
        "digit_size": 4,
        "bits_per_digit": 30,
        "ob_digit_ptr": 0xA000,
        "ob_digit_type": "digit *",
        "ob_digit": [{"idx": 0, "digit": 42}],
        "layout": "compact (_PyLongValue with lv_tag)",
        "lv_tag": 8,
        "lv_tag_type": "uintptr_t",
        "lv_tag_sign_bits": 0,
        "lv_tag_digit_count": 1,
    }


@pytest.fixture
def structure_zero() -> dict:
    """IntStructure для нуля (одна цифра 0)."""
    return {
        "_info_type": "PyLongObject *",
        "_info_type_py": "int",
        "_info_repr": "0",
        "_info_ptr": 0x9000,
        "ndigits": 0,
        "sign": 1,
        "digit_size": 4,
        "bits_per_digit": 30,
        "ob_digit_ptr": 0xA000,
        "ob_digit_type": "digit *",
        "ob_digit": [{"idx": 0, "digit": 0}],
        "layout": "compact (_PyLongValue with lv_tag)",
        "lv_tag": 1,
        "lv_tag_type": "uintptr_t",
        "lv_tag_sign_bits": 1,
        "lv_tag_digit_count": 0,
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


# ---------------------------------------------------------------------------
# _get_int_digits_table
# ---------------------------------------------------------------------------


def test_get_int_digits_table_returns_prettytable(structure_int_312):
    table = fmt_int._get_int_digits_table(structure_int_312)
    assert isinstance(table, PrettyTable)


def test_get_int_digits_table_title(structure_int_312):
    table = fmt_int._get_int_digits_table(structure_int_312)
    assert "digit *ob_digit" in str(table)


def test_get_int_digits_table_row_count(structure_int_312):
    table = fmt_int._get_int_digits_table(structure_int_312)
    assert len(table.rows) == 1


def test_get_int_digits_table_contains_digit(structure_int_312):
    text = str(fmt_int._get_int_digits_table(structure_int_312))
    assert "42" in text


def test_get_int_digits_table_zero(structure_zero):
    text = str(fmt_int._get_int_digits_table(structure_zero))
    assert "0" in text


def test_get_int_digits_table_multi_digit():
    structure = {
        "ob_digit_type": "digit *",
        "ob_digit": [
            {"idx": 0, "digit": 123},
            {"idx": 1, "digit": 456},
        ],
    }
    table = fmt_int._get_int_digits_table(structure)
    assert len(table.rows) == 2


# ---------------------------------------------------------------------------
# inspect_int
# ---------------------------------------------------------------------------


def test_inspect_int_returns_str(structure_int_312):
    out = fmt_int.inspect_int(structure_int_312)
    assert isinstance(out, str)
    assert out


def test_inspect_int_contains_greeting(structure_int_312):
    out = fmt_int.inspect_int(structure_int_312)
    assert out.startswith("type: int")


def test_inspect_int_contains_object_table(structure_int_312):
    out = fmt_int.inspect_int(structure_int_312)
    assert "PyLongObject *object" in out


def test_inspect_int_contains_digits_table(structure_int_312):
    out = fmt_int.inspect_int(structure_int_312)
    assert "digit *ob_digit" in out


def test_inspect_int_sections_count(structure_int_312):
    out = fmt_int.inspect_int(structure_int_312)
    parts = out.split("\n\n")
    # greeting + object table + digits table = 3 части
    assert len(parts) == 3


def test_inspect_int_311_layout(structure_int_311):
    out = fmt_int.inspect_int(structure_int_311)
    assert "legacy" in out
    assert "ob_size" in out


def test_inspect_int_312_layout(structure_int_312):
    out = fmt_int.inspect_int(structure_int_312)
    assert "compact" in out
    assert "lv_tag" in out


def test_inspect_zero(structure_zero):
    out = fmt_int.inspect_int(structure_zero)
    assert "type: int" in out
    assert "PyLongObject *object" in out
