from typing import Any, TypeAlias
from ._core import get_structure  # type: ignore[import-not-found,import-untyped]
from .formatters.fmt_dict import inspect_dict
from .formatters.fmt_set import inspect_set


Inspectable: TypeAlias = frozenset[Any] | dict[Any, Any] | set[Any]


def inspect(obj: Inspectable, /) -> str:
    """Показать расширенную информацию о внутреннем устройстве объекта."""
    if isinstance(obj, (frozenset, dict, set)):
        structure = get_structure(obj)
    else:
        raise TypeError(f"inspect() does not support type '{type(obj).__name__}' yet")

    if isinstance(obj, dict):
        return inspect_dict(obj, structure)
    elif isinstance(obj, (frozenset, set)):
        return inspect_set(obj, structure)


def show(obj: Inspectable, /) -> None:
    print(inspect(obj))
