"""Unit-тесты для get_structure (int)."""

import sys


from cpython_internals_inspector import get_structure


def _is_compact_layout(structure: dict) -> bool:
    return "lv_tag" in structure


def test_get_structure_int_returns_dict():
    result = get_structure(42)
    assert isinstance(result, dict)


def test_get_structure_int_has_common_fields():
    result = get_structure(42)
    for field in (
        "_info_type",
        "_info_type_py",
        "_info_repr",
        "_info_ptr",
        "ndigits",
        "sign",
        "digit_size",
        "bits_per_digit",
        "ob_digit_ptr",
        "ob_digit_type",
        "ob_digit",
        "layout",
    ):
        assert field in result, f"missing field: {field}"


def test_get_structure_int_type_c():
    result = get_structure(42)
    assert result["_info_type"] == "PyLongObject *"


def test_get_structure_int_type_py():
    result = get_structure(42)
    assert result["_info_type_py"] == "int"


def test_get_structure_int_repr():
    result = get_structure(42)
    assert result["_info_repr"] == "42"


def test_get_structure_int_zero():
    result = get_structure(0)
    assert result["ndigits"] == 0
    assert result["sign"] == 1


def test_get_structure_int_positive_sign():
    result = get_structure(42)
    assert result["sign"] == 0


def test_get_structure_int_negative_sign():
    result = get_structure(-42)
    assert result["sign"] == 2


def test_get_structure_int_small_ndigits():
    result = get_structure(42)
    assert result["ndigits"] == 1


def test_get_structure_int_large_ndigits():
    # 2**100 требует несколько цифр
    result = get_structure(2**100)
    assert result["ndigits"] >= 2


def test_get_structure_int_digit_size():
    result = get_structure(42)
    assert result["digit_size"] in (2, 4)


def test_get_structure_int_bits_per_digit():
    result = get_structure(42)
    assert result["bits_per_digit"] in (15, 30)


def test_get_structure_int_ob_digit_length():
    result = get_structure(42)
    assert len(result["ob_digit"]) == max(1, result["ndigits"])


def test_get_structure_int_ob_digit_values():
    result = get_structure(42)
    assert result["ob_digit"][0]["digit"] == 42
    assert result["ob_digit"][0]["idx"] == 0


def test_get_structure_int_negative_ob_digit():
    result = get_structure(-42)
    assert result["ob_digit"][0]["digit"] == 42


def test_get_structure_int_layout_string():
    result = get_structure(42)
    assert result["layout"] in (
        "legacy (ob_size + ob_digit)",
        "compact (_PyLongValue with lv_tag)",
    )


def test_get_structure_int_layout_matches_version():
    result = get_structure(42)
    if sys.version_info >= (3, 12):
        assert _is_compact_layout(result)
        assert "lv_tag" in result
        assert "lv_tag_sign_bits" in result
        assert "lv_tag_digit_count" in result
        assert "ob_size" not in result
    else:
        assert not _is_compact_layout(result)
        assert "ob_size" in result
        assert "lv_tag" not in result
