from typing import Any, TypedDict
from .struct_common import CommonFields


class SetentryStructDesc(TypedDict):
    """Описание структуры setentry (элемент table[] / smalltable[])."""

    _info_type: str  # "setentry"
    _info_tsize: int  # sizeof(setentry): 16 (64-bit) | 8 (32-bit)
    _info_type__hash: str  # "Py_hash_t"
    _info_tsize__hash: int  # sizeof(Py_hash_t): 4 | 8
    _info_type_key: str  # "PyObject *"
    _info_tsize_key: int  # sizeof(PyObject *): 4 | 8


class SetEntry(TypedDict):
    """Одна ячейка table[] (setentry)."""

    hash: int
    key: int  # адрес ключа или None для пустого/удалённого слота


class SetStructure(CommonFields, TypedDict):
    """Результат get_set_structure()."""

    _info_ptr__smalltable: int | None
    _info_ptr__table: int | None
    _info_bytes__smalltable: int  # PySet_MINSIZE == 8

    _info_type__fill: str  # "Py_ssize_t"
    _info_tsize__fill: int  # sizeof(Py_ssize_t): 4 | 8
    _info_type__finger: str  # "Py_ssize_t"
    _info_tsize__finger: int  # sizeof(Py_ssize_t): 4 | 8
    _info_type__hash: str  # "Py_hash_t"
    _info_tsize__hash: int  # sizeof(Py_hash_t): 4 | 8
    _info_type__mask: str  # "Py_ssize_t"
    _info_tsize__mask: int  # sizeof(Py_ssize_t): 4 | 8
    _info_type__smalltable: str  # "setentry[]"
    _info_type__table: str  # "setentry *"
    _info_type__used: str  # "Py_ssize_t"
    _info_tsize__used: int  # sizeof(Py_ssize_t): 4 | 8

    _info_values__smalltable: list[Any]
    _info_values__table: list[Any]
    fill: int
    finger: int
    hash: int
    mask: int
    smalltable: list[SetEntry]
    table: list[SetEntry]
    used: int

    # weakreflist
    _info_ptr__weakreflist: int | None
    _info_type__weakreflist: str  # "PyObject *"
    _info_tsize__weakreflist: int  # sizeof(PyObject *): 4 | 8

    _info_item_struct__setentry: SetentryStructDesc
