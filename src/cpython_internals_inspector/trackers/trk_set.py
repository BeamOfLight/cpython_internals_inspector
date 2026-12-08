from typing import Any, Hashable, Iterable

from .trk_base import BaseTracker


class SetTracker(BaseTracker[set[Any]]):
    _target_type = set

    def add(self, object: Hashable) -> None:
        self._obj.add(object)
        self._show_diff()

    def remove(self, object: Hashable) -> None:
        self._obj.remove(object)
        self._show_diff()

    def discard(self, object: Hashable) -> None:
        self._obj.discard(object)
        self._show_diff()

    def pop(self) -> Any:
        result = self._obj.pop()
        self._show_diff()
        return result

    def clear(self) -> None:
        self._obj.clear()
        self._show_diff()

    def update(self, *others: Iterable[Hashable]) -> None:
        self._obj.update(*others)
        self._show_diff()

    def intersection_update(self, *others: Iterable[Hashable]) -> None:
        self._obj.intersection_update(*others)
        self._show_diff()

    def difference_update(self, *others: Iterable[Hashable]) -> None:
        self._obj.difference_update(*others)
        self._show_diff()

    def symmetric_difference_update(self, other: Iterable[Hashable]) -> None:
        self._obj.symmetric_difference_update(other)
        self._show_diff()
