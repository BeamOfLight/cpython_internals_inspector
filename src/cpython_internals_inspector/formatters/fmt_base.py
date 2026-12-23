from abc import ABC, abstractmethod
from typing import Generic
from ..c._core import get_structure
from ..utils import _get_greeting
from ..types import T, Inspectable


class BaseFormatter(Generic[T], ABC):
    _target_type: type[Inspectable]

    def __init__(self, obj: T, *, show_comments: bool = True):
        if not isinstance(obj, self._target_type):
            raise TypeError(
                f"Expected type: {self._target_type}. Current type: {type(obj)}"
            )

        self._obj = obj
        self._structure = get_structure(obj)
        self._show_comments = show_comments

    @abstractmethod
    def _get_report_parts(self) -> list[str]: ...

    def inspect(self) -> str:
        """Сформировать человекочитаемый отчёт из словаря get_structure()."""

        parts = [_get_greeting(self._obj, self._structure)]
        parts.extend(self._get_report_parts())
        return "\n\n".join(parts)
