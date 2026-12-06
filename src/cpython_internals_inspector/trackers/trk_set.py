from typing import Any, Hashable
from .trk_base import BaseTracker


class SetTracker(BaseTracker[set[Any]]):
    def add(self, object: Hashable):
        self._obj.add(object)
        self._show_diff()

    def pop(self):
        result = self._obj.pop()
        self._show_diff()
        return result

    def remove(self, object: Hashable):
        self._obj.remove(object)
        self._show_diff()

    def clear(self):
        self._obj.clear()
        self._show_diff()
