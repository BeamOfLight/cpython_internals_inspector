from typing import Any, TypedDict
from .struct_common import CommonFields


class SetentryStructDesc(TypedDict):
    """Описание структуры setentry (элемент table[] / smalltable[])."""

    _info_type: str  # "setentry"
    _info_tsize: int  # sizeof(setentry): 16 (64-bit) | 8 (32-bit)
    _info_type_hash: str  # "Py_hash_t"
    _info_tsize_hash: int  # sizeof(Py_hash_t): 4 | 8
    _info_type_key: str  # "PyObject *"
    _info_tsize_key: int  # sizeof(PyObject *): 4 | 8


class SetEntry(TypedDict):
    """Одна ячейка table[] (setentry)."""

    hash: int
    key: int  # адрес ключа или None для пустого/удалённого слота


class SetStructure(CommonFields, TypedDict):
    """Результат get_set_structure()."""

    _info_ptr_smalltable: int | None
    _info_ptr_table: int | None
    _info_size_smalltable: int  # PySet_MINSIZE == 8

    _info_type_fill: str  # "Py_ssize_t"
    _info_tsize_fill: int  # sizeof(Py_ssize_t): 4 | 8
    _info_type_finger: str  # "Py_ssize_t"
    _info_tsize_finger: int  # sizeof(Py_ssize_t): 4 | 8
    _info_type_hash: str  # "Py_hash_t"
    _info_tsize_hash: int  # sizeof(Py_hash_t): 4 | 8
    _info_type_mask: str  # "Py_ssize_t"
    _info_tsize_mask: int  # sizeof(Py_ssize_t): 4 | 8
    _info_type_smalltable: str  # "setentry[]"
    _info_type_table: str  # "setentry *"
    _info_type_used: str  # "Py_ssize_t"
    _info_tsize_used: int  # sizeof(Py_ssize_t): 4 | 8

    _info_values_smalltable: list[Any]
    _info_values_table: list[Any]
    fill: int
    finger: int
    hash: int
    mask: int
    smalltable: list[SetEntry]
    table: list[SetEntry]
    used: int

    # weakreflist
    _info_ptr_weakreflist: int | None
    _info_type_weakreflist: str  # "PyObject *"
    _info_tsize_weakreflist: int  # sizeof(PyObject *): 4 | 8

    _info_item_struct_setentry: SetentryStructDesc
