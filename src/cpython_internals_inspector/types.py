from typing import Any, TypeVar


Inspectable = (
    dict[Any, Any] | frozenset[Any] | list[Any] | set[Any] | tuple[Any, ...] | int
)

T = TypeVar("T", bound=Inspectable)
