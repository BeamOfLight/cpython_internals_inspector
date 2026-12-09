"""Сравнение состояний объектов и форматирование diff.

Модуль не зависит от BaseTracker: функции принимают уже готовые
словари состояний и возвращают отформатированный текст.
"""

from typing import Any, Final

from deepdiff import DeepDiff

from ..utils import _ptr_format


_KEY_SLOT_WIDTH: Final = 45
_VALUE_SLOT_WIDTH: Final = 15

# Ключи, значения которых нужно форматировать как строки
_STR_KEY_SUBSTR: Final = "_info_values_"
# Ключи, значения которых нужно форматировать как hex-адреса
_HEX_KEY_SUBSTRS: Final = ("_info_ptr_", "ob_item[")
_HEX_KEY_SUFFIXES: Final = ("_ptr", "hash", "].me_key", "].me_value")


def get_stripped_key(key: str) -> str:
    """Преобразовать ключ DeepDiff в читаемый вид.

    'root['ma_keys']['dk_kind']' -> 'ma_keys.dk_kind'
    """
    return (
        key.replace("']['", ".")
        .replace("root['", "")
        .replace("']", "")
        .replace("]['", "].")
    )


def format_diff_value(key: str, value: Any) -> str:
    """Отформатировать значение для вывода в diff."""
    if value is None:
        return "NULL"
    if _STR_KEY_SUBSTR in key:
        return str(value)

    hex_mode = key.endswith(_HEX_KEY_SUFFIXES)
    if not hex_mode:
        for key_substr in _HEX_KEY_SUBSTRS:
            if key_substr in key:
                hex_mode = True
                break

    if hex_mode:
        return _ptr_format(value)

    return str(value)


def format_changed_row(key: str, data: dict) -> str:
    """Одна строка для values_changed / type_changes."""
    stripped = get_stripped_key(key)
    old = format_diff_value(stripped, data.get("old_value"))
    new = format_diff_value(stripped, data.get("new_value"))
    return f"  {stripped:{_KEY_SLOT_WIDTH}} {old:>{_VALUE_SLOT_WIDTH}} => {new}"


def format_dict_item(key: str, data: Any) -> str:
    """Одна строка для iterable_item_added / iterable_item_removed."""
    stripped = get_stripped_key(key)
    return f"  {stripped:{_KEY_SLOT_WIDTH}} {data}"


def format_plain_item(key: str) -> str:
    """Одна строка для dictionary_item_added."""
    return f"  {get_stripped_key(key)}"


def _parse_values_changed(diff: dict) -> list[str]:
    parts: list[str] = []
    for field in ("values_changed", "type_changes"):
        if field not in diff:
            continue
        for key, data in diff[field].items():
            parts.append(format_changed_row(key, data))
    return parts


def _parse_iterable_items(diff: dict, diff_key: str) -> list[str]:
    return [format_dict_item(key, data) for key, data in diff[diff_key].items()]


def _parse_dictionary_items(diff: dict) -> list[str]:
    return [format_plain_item(item) for item in diff["dictionary_item_added"]]


def format_diff(diff: dict) -> str:
    """Отформатировать результат DeepDiff в человекочитаемый текст."""
    parts: list[str] = []

    if "values_changed" in diff or "type_changes" in diff:
        parts.append("Values changed:")
        parts.extend(_parse_values_changed(diff))

    if "iterable_item_added" in diff:
        parts.append("Iterable item added:")
        parts.extend(_parse_iterable_items(diff, "iterable_item_added"))

    if "dictionary_item_added" in diff:
        parts.append("Dictionary item added:")
        parts.extend(_parse_dictionary_items(diff))

    if "iterable_item_removed" in diff:
        parts.append("Iterable item removed:")
        parts.extend(_parse_iterable_items(diff, "iterable_item_removed"))

    return "\n".join(parts)


def compare_states(old_state: dict, new_state: dict) -> tuple[str, dict[str, Any]]:
    """Сравнить два состояния и вернуть кортеж (formatted_diff, raw_diff)"""
    raw_diff = DeepDiff(old_state, new_state)
    return format_diff(raw_diff), raw_diff
