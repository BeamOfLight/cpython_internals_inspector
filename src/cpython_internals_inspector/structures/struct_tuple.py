"""TypedDict-описания структуры PyTupleObject (результат get_tuple_structure)."""

from typing import Any, NotRequired, TypedDict

from .struct_common import CommonFields


class TupleStructure(CommonFields, TypedDict):
    """Результат get_tuple_structure()."""

    _info_type__ob_size: str  # "Py_ssize_t"
    _info_tsize__ob_size: int  # sizeof(Py_ssize_t): 4 | 8
    _info_ptr__ob_item: int | None
    _info_type__ob_item: str  # "PyObject **"
    _info_values__ob_item: list[Any]
    ob_item: list[int]
    ob_size: int

    # Python 3.14+
    ob_hash: NotRequired[int]
    _info_type__ob_hash: NotRequired[str]  # "Py_hash_t"
    _info_tsize__ob_hash: NotRequired[int]  # sizeof(Py_hash_t): 4 | 8
