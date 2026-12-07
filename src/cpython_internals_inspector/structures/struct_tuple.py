"""TypedDict-описания структуры PyTupleObject (результат get_tuple_structure)."""

from typing import Any, TypedDict

from .struct_common import CommonFields


class TupleItem(TypedDict):
    """Один элемент ob_item[]."""

    idx: int
    ptr: int | None  # адрес PyObject * или None
    value: Any  # реальное значение или None


class TupleStructure(CommonFields, TypedDict):
    """Результат get_tuple_structure()."""

    ob_size: int
    ob_size_type: str  # "Py_ssize_t"
    ob_item_ptr: int | None
    ob_item_type: str  # "PyObject **"
    ob_item: list[TupleItem]
