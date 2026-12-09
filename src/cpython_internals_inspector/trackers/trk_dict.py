from typing import Any, Hashable

from .trk_base import BaseTracker
from .probing import emulate_probing


_SENTINEL = object()


class DictTracker(BaseTracker[dict[Any, Any]]):
    _target_type = dict

    def __getitem__(self, key):
        print(emulate_probing(key, self.state))

        res = None
        try:
            res = self._obj[key]
        except KeyError as exc:
            print(f"Key was not found: {exc}")
        return res

    def __setitem__(self, key, value):
        print(emulate_probing(key, self.state), end="\n\n")

        self._obj[key] = value
        self._show_diff()

    def __delitem__(self, key):
        print(emulate_probing(key, self.state))

        del self._obj[key]
        self._show_diff()

    def setdefault(self, key: Hashable, default: Any = None) -> Any:
        result = self._obj.setdefault(key, default)
        self._show_diff()
        return result

    def update(self, *args, **kwargs) -> None:
        self._obj.update(*args, **kwargs)
        self._show_diff()

    def pop(self, key: Hashable, default: Any = _SENTINEL) -> Any:
        if default is _SENTINEL:
            result = self._obj.pop(key)
        else:
            result = self._obj.pop(key, default)
        self._show_diff()
        return result

    def popitem(self) -> tuple[Hashable, Any]:
        result = self._obj.popitem()
        self._show_diff()
        return result

    def clear(self) -> None:
        self._obj.clear()
        self._show_diff()
