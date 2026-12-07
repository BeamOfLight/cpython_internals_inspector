"""TypedDict-описания структуры PyListObject (результат get_list_structure)."""

from typing import Any, TypedDict

from .struct_common import CommonFields


class ListItem(TypedDict):
    """Один элемент ob_item[]."""

    idx: int
    ptr: int | None  # адрес PyObject * или None для пустого слота
    value: Any  # реальное значение или None


class ListStructure(CommonFields, TypedDict):
    """Результат get_list_structure()."""

    ob_size: int
    ob_size_type: str  # "Py_ssize_t"
    allocated: int
    allocated_type: str  # "Py_ssize_t"
    ob_item_ptr: int | None
    ob_item_type: str  # "PyObject **"
    ob_item: list[ListItem]
