from typing import Any, Iterable

from .trk_base import BaseTracker


class ListTracker(BaseTracker[list[Any]]):
    _target_type = list

    def append(self, object: Any) -> None:
        self._obj.append(object)
        self._show_diff()

    def extend(self, iterable: Iterable[Any]) -> None:
        self._obj.extend(iterable)
        self._show_diff()

    def insert(self, index: int, object: Any) -> None:
        self._obj.insert(index, object)
        self._show_diff()

    def remove(self, object: Any) -> None:
        self._obj.remove(object)
        self._show_diff()

    def pop(self, index: int = -1) -> Any:
        result = self._obj.pop(index)
        self._show_diff()
        return result

    def clear(self) -> None:
        self._obj.clear()
        self._show_diff()

    def __setitem__(self, index, value) -> None:
        self._obj[index] = value
        self._show_diff()

    def __delitem__(self, index) -> None:
        del self._obj[index]
        self._show_diff()

    def sort(self, *, key=None, reverse: bool = False) -> None:
        self._obj.sort(key=key, reverse=reverse)
        self._show_diff()

    def reverse(self) -> None:
        self._obj.reverse()
        self._show_diff()
