"""TypedDict-описания структуры PyListObject (результат get_list_structure)."""

from typing import Any, TypedDict

from .struct_common import CommonFields


class ListStructure(CommonFields, TypedDict):
    """Результат get_list_structure()."""

    _info_ptr_ob_item: int | None
    _info_type_allocated: str  # "Py_ssize_t"
    _info_tsize_allocated: int  # sizeof(Py_ssize_t): 4 | 8
    _info_type_ob_item: str  # "PyObject **"
    _info_type_ob_size: str  # "Py_ssize_t"
    _info_tsize_ob_size: int  # sizeof(Py_ssize_t): 4 | 8
    _info_values_ob_item: list[Any]
    allocated: int
    ob_item: list[int]
    ob_size: int
