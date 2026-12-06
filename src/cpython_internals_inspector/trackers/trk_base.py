from typing import Final, Generic, TypeVar
from deepdiff import DeepDiff
from .._core import get_structure
from ..utils import _ptr_format
from ..main import inspect, show, Inspectable


T = TypeVar("T", bound=Inspectable)


KEY_SLOT_WIDTH: Final = 30
VALUE_SLOT_WIDTH: Final = 20


class BaseTracker(Generic[T]):
    def __init__(self, obj: T):
        self._obj = obj
        self._state = get_structure(obj)
        self._last_diff = None

    @staticmethod
    def _get_stripped_key(key: str) -> str:
        return (
            key.replace("']['", ".")
            .replace("root['", "")
            .replace("']", "")
            .replace("]['", "].")
        )

    def get_object(self) -> T:
        return self._obj

    def get_state(self) -> dict:
        return self._state

    def inspect(self) -> str:
        return inspect(self._obj)

    def show(self) -> None:
        show(self._obj)

    def _show_diff(self):
        new_state = get_structure(self._obj)
        self._last_diff = DeepDiff(self._state, new_state)
        self._state = new_state
        print(self._parse_last_diff())

    def _parse_last_diff(self):
        parts = []
        if "values_changed" in self._last_diff or "type_changes" in self._last_diff:
            parts.append("Values changed:")
            for field in ("values_changed", "type_changes"):
                if field not in self._last_diff:
                    continue
                for key, data in self._last_diff[field].items():
                    old_value = data.get("old_value")
                    new_value = data.get("new_value")
                    stripped_key = self._get_stripped_key(key)
                    if stripped_key.endswith(("_ptr", "hash", "].me_value")):
                        old_value = _ptr_format(old_value)
                        new_value = _ptr_format(new_value)
                    old_value = "NULL" if old_value is None else str(old_value)
                    new_value = "NULL" if new_value is None else str(new_value)

                    parts.append(
                        f"  {stripped_key:{KEY_SLOT_WIDTH}} {old_value:>{VALUE_SLOT_WIDTH}} => {new_value}"
                    )

        if "iterable_item_added" in self._last_diff:
            parts.append("Iterable item added:")
            for key, data in self._last_diff["iterable_item_added"].items():
                parts.append(
                    f"  {self._get_stripped_key(key):{KEY_SLOT_WIDTH}} {str(data)}"
                )

        if "dictionary_item_added" in self._last_diff:
            parts.append("Dictionary item added:")
            for item in self._last_diff["dictionary_item_added"]:
                parts.append(f"  {self._get_stripped_key(item)}")

        if "iterable_item_removed" in self._last_diff:
            parts.append("Iterable item removed:")
            for key, data in self._last_diff["iterable_item_removed"].items():
                parts.append(
                    f"  {self._get_stripped_key(key):{KEY_SLOT_WIDTH}} {str(data)}"
                )

        return "\n".join(parts)
