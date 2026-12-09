"""TypedDict-описания структуры PyLongObject (результат get_int_structure).

Набор полей зависит от версии CPython:
  3.11  — ob_size
  3.12+ — lv_tag, lv_tag_sign_bits, lv_tag_digit_count
"""

from typing import NotRequired, TypedDict

from .struct_common import CommonFields


class IntStructure(CommonFields, TypedDict):
    """Результат get_int_structure()."""

    _info_ndigits: int
    _info_sign: int
    _info_digit_size: int
    _info_bits_per_digit: int
    _info_ptr_ob_digit: int | None
    _info_type_ob_digit: str  # "digit *"
    ob_digit: list[int]
    _info_layout: (
        str  # "legacy (ob_size + ob_digit)" | "compact (_PyLongValue with lv_tag)"
    )

    # Python 3.11
    ob_size: NotRequired[int]
    _info_type_ob_size: NotRequired[str]  # "Py_ssize_t"

    # Python 3.12+
    lv_tag: NotRequired[int]
    _info_type_lv_tag: NotRequired[str]  # "uintptr_t"
    _info_lv_tag_sign_bits: NotRequired[int]
    _info_lv_tag_digit_count: NotRequired[int]
