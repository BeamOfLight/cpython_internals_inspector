from typing import Any
from .c._core import get_structure  # type: ignore[import-not-found,import-untyped]
from .formatters.fmt_dict import inspect_dict
from .formatters.fmt_list import inspect_list
from .formatters.fmt_set import inspect_set
from .formatters.fmt_tuple import inspect_tuple

Inspectable = dict[Any, Any] | frozenset[Any] | list[Any] | set[Any] | tuple[Any, ...]


def inspect(obj):
    structure = get_structure(obj)
    if isinstance(obj, dict):
        return inspect_dict(structure)
    elif isinstance(obj, (frozenset, set)):
        return inspect_set(structure)
    elif isinstance(obj, list):
        return inspect_list(structure)
    elif isinstance(obj, tuple):
        return inspect_tuple(structure)


def show(obj: Inspectable, /) -> None:
    print(inspect(obj))
