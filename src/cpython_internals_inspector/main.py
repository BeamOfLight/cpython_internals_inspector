from typing import Any, TypeAlias
from .c._core import get_structure  # type: ignore[import-not-found,import-untyped]
from .formatters.fmt_dict import inspect_dict
from .formatters.fmt_list import inspect_list
from .formatters.fmt_set import inspect_set


Inspectable: TypeAlias = dict[Any, Any] | frozenset[Any] | list[Any] | set[Any]


def inspect(obj: Inspectable, /) -> str:
    """Показать расширенную информацию о внутреннем устройстве объекта."""
    structure = get_structure(obj)

    if isinstance(obj, dict):
        return inspect_dict(structure)
    elif isinstance(obj, (frozenset, set)):
        return inspect_set(structure)
    elif isinstance(obj, list):
        return inspect_list(structure)


def show(obj: Inspectable, /) -> None:
    print(inspect(obj))
