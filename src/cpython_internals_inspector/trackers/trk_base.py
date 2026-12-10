from typing import Any, Generic, TypeVar
from ..c._core import get_structure
from ..main import inspect, show, show_structure, Inspectable
from .diff import compare_states


T = TypeVar("T", bound=Inspectable)


class BaseTracker(Generic[T]):
    _target_type: type[Inspectable] = dict

    def __init__(self, obj: T, show_info: bool = True):
        if not isinstance(obj, self._target_type):
            raise TypeError(
                f"Expected type: {self._target_type}. Current type: {type(obj)}"
            )
        self._obj = obj
        self._state = get_structure(obj)
        self._last_diff: dict[str, Any] = {}
        self._show_info = show_info

    @property
    def object(self) -> T:
        return self._obj

    @property
    def state(self) -> dict:
        return self._state

    def inspect(self) -> str:
        return inspect(self._obj)

    def show(self) -> None:
        show(self._obj)

    def show_structure(self) -> None:
        show_structure(self._obj)

    def _show_diff(self) -> None:
        new_state = get_structure(self._obj)
        formatted_diff, self._last_diff = compare_states(
            self._state, new_state, show_info=self._show_info
        )
        self._state = new_state
        print(formatted_diff)
