"""TypedDict-описания структуры PyLongObject (результат get_int_structure).

Набор полей зависит от версии CPython:
  3.11  — ob_size
  3.12+ — lv_tag, lv_tag_sign_bits, lv_tag_digit_count

Поля, записанные через SET_FIELD_WITH_TYPE, имеют пару:
  _info_type_<field>  — имя C-типа
  _info_tsize_<field> — размер типа в байтах
"""

from typing import NotRequired, TypedDict

from .struct_common import CommonFields


class IntStructure(CommonFields, TypedDict):
    """Результат get_int_structure()."""

    _info__ndigits: int
    _info__sign: int
    _info_tsize__digit: int  # sizeof(digit): 2 (PyLong_SHIFT=15) | 4 (PyLong_SHIFT=30)
    _info__bits_per_digit: int  # PyLong_SHIFT: 15 | 30
    _info_type__ob_digit: str  # "digit *"
    # "legacy (ob_size + ob_digit)" | "compact (_PyLongValue with lv_tag)"
    _info__layout: str
    ob_digit: list[int]

    # Python 3.11
    ob_size: NotRequired[int]
    _info_type__ob_size: NotRequired[str]  # "Py_ssize_t"
    _info_tsize__ob_size: NotRequired[int]  # sizeof(Py_ssize_t): 4 | 8

    # Python 3.12+
    lv_tag: NotRequired[int]
    _info_type__lv_tag: NotRequired[str]  # "uintptr_t"
    _info_tsize__lv_tag: NotRequired[int]  # sizeof(uintptr_t): 4 (32-bit) | 8 (64-bit)
    _info__lv_tag_sign_bits: NotRequired[int]
    _info__lv_tag_digit_count: NotRequired[int]
