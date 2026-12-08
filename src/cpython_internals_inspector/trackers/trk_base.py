from typing import Any, Final, Generic, TypeVar
from deepdiff import DeepDiff
from ..c._core import get_structure
from ..utils import _ptr_format
from ..main import inspect, show, Inspectable


T = TypeVar("T", bound=Inspectable)


_KEY_SLOT_WIDTH: Final = 30
_VALUE_SLOT_WIDTH: Final = 20

# Ключи, значения которых нужно форматировать как hex-адреса
_HEX_KEY_SUFFIXES: Final = ("_ptr", "hash", "].me_value")


class BaseTracker(Generic[T]):
    _target_type: type[Inspectable] = dict

    def __init__(self, obj: T):
        if not isinstance(obj, self._target_type):
            raise TypeError(
                f"Expected type: {self._target_type}. Current type: {type(obj)}"
            )
        self._obj = obj
        self._state = get_structure(obj)
        self._last_diff: dict[str, Any] = {}

    @staticmethod
    def _get_stripped_key(key: str) -> str:
        return (
            key.replace("']['", ".")
            .replace("root['", "")
            .replace("']", "")
            .replace("]['", "].")
        )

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

    def _show_diff(self):
        new_state = get_structure(self._obj)
        self._last_diff = DeepDiff(self._state, new_state)
        self._state = new_state
        print(self._parse_last_diff())

    def _format_diff_value(self, key: str, value: Any) -> str:
        """Отформатировать значение для вывода в diff."""
        if value is None:
            return "NULL"
        if key.endswith(_HEX_KEY_SUFFIXES):
            return _ptr_format(value)
        return str(value)

    def _format_changed_row(self, key: str, data: dict) -> str:
        """Одна строка для values_changed / type_changes."""
        stripped = self._get_stripped_key(key)
        old = self._format_diff_value(stripped, data.get("old_value"))
        new = self._format_diff_value(stripped, data.get("new_value"))
        return f"  {stripped:{_KEY_SLOT_WIDTH}} {old:>{_VALUE_SLOT_WIDTH}} => {new}"

    def _format_dict_item(self, key: str, data: Any) -> str:
        """Одна строка для iterable_item_added / iterable_item_removed."""
        stripped = self._get_stripped_key(key)
        return f"  {stripped:{_KEY_SLOT_WIDTH}} {data}"

    def _format_plain_item(self, key: str) -> str:
        """Одна строка для dictionary_item_added."""
        return f"  {self._get_stripped_key(key)}"

    def _parse_values_changed(self) -> list[str]:
        """Секция 'Values changed:' из values_changed и type_changes."""
        parts: list[str] = []
        for field in ("values_changed", "type_changes"):
            if field not in self._last_diff:
                continue
            for key, data in self._last_diff[field].items():
                parts.append(self._format_changed_row(key, data))
        return parts

    def _parse_iterable_items(self, diff_key: str) -> list[str]:
        """Секция для iterable_item_added / iterable_item_removed."""
        return [
            self._format_dict_item(key, data)
            for key, data in self._last_diff[diff_key].items()
        ]

    def _parse_dictionary_items(self) -> list[str]:
        """Секция для dictionary_item_added."""
        return [
            self._format_plain_item(item)
            for item in self._last_diff["dictionary_item_added"]
        ]

    def _parse_last_diff(self) -> str:
        parts: list[str] = []

        if "values_changed" in self._last_diff or "type_changes" in self._last_diff:
            parts.append("Values changed:")
            parts.extend(self._parse_values_changed())

        if "iterable_item_added" in self._last_diff:
            parts.append("Iterable item added:")
            parts.extend(self._parse_iterable_items("iterable_item_added"))

        if "dictionary_item_added" in self._last_diff:
            parts.append("Dictionary item added:")
            parts.extend(self._parse_dictionary_items())

        if "iterable_item_removed" in self._last_diff:
            parts.append("Iterable item removed:")
            parts.extend(self._parse_iterable_items("iterable_item_removed"))

        return "\n".join(parts)
