"""TypedDict-описания структуры PyLongObject (результат get_int_structure).

Набор полей зависит от версии CPython:
  3.11  — ob_size
  3.12+ — lv_tag, lv_tag_sign_bits, lv_tag_digit_count
"""

from typing import NotRequired, TypedDict

from .struct_common import CommonFields


class IntDigit(TypedDict):
    """Одна "цифра" числа."""

    idx: int
    digit: int


class IntStructure(CommonFields, TypedDict):
    """Результат get_int_structure()."""

    ndigits: int
    sign: int
    digit_size: int
    bits_per_digit: int
    ob_digit_ptr: int | None
    ob_digit_type: str  # "digit *"
    ob_digit: list[IntDigit]
    layout: str  # "legacy (ob_size + ob_digit)" | "compact (_PyLongValue with lv_tag)"

    # Python 3.11
    ob_size: NotRequired[int]
    ob_size_type: NotRequired[str]  # "Py_ssize_t"

    # Python 3.12+
    lv_tag: NotRequired[int]
    lv_tag_type: NotRequired[str]  # "uintptr_t"
    lv_tag_sign_bits: NotRequired[int]
    lv_tag_digit_count: NotRequired[int]
