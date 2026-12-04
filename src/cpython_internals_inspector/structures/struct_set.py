"""TypedDict-описания структуры PySetObject (результат get_set_structure)."""

from typing import Any, TypedDict


class SetEntry(TypedDict):
    """Одна ячейка table[] (setentry)."""

    idx: int
    hash: int
    key_ptr: int | None  # адрес ключа или None для пустого/удалённого слота
    key: Any  # реальный ключ или None


class SetStructure(TypedDict):
    """Результат get_set_structure()."""

    type: str  # "PySetObject *" | "PySetObject *"
    fill: int
    fill_type: str  # "Py_ssize_t"
    used: int
    used_type: str  # "Py_ssize_t"
    mask: int
    mask_type: str  # "Py_ssize_t"
    hash: int
    hash_type: str  # "Py_hash_t"
    finger: int
    finger_type: str  # "Py_ssize_t"
    table_ptr: int | None
    table_type: str  # "setentry *"
    table: list[SetEntry]
    smalltable_ptr: int | None
    smalltable_size: int  # 8
    smalltable_type: str  # "setentry[]"
    smalltable: list[SetEntry]
