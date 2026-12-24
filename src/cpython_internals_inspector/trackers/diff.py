"""Сравнение состояний объектов и форматирование diff.

Модуль не зависит от BaseTracker: функции принимают уже готовые
словари состояний и возвращают отформатированный текст.
"""

from typing import Any, Final

from deepdiff import DeepDiff

from ..utils import _ptr_format, _cut_long_str


_MAX_REPR_WIDTH: Final = 120
_NEW_VALUE_SLOT_WIDTH: Final = 90
_VALUE_SLOT_WIDTH: Final = 30
_KEY_PADDING: Final = 2  # минимальный отступ после самого длинного ключа


# Ключи, значения которых нужно форматировать как строки
_STR_KEY_SUBSTRS: Final = ("_info_values__", "*")
# Ключи, значения которых нужно форматировать как hex-адреса
_HEX_KEY_SUBSTRS: Final = ("_info_ptr__", "ob_item[")
_HEX_KEY_SUFFIXES: Final = ("_ptr", "hash", "].me_key", "].me_value")

# Префикс служебных ключей, которые можно скрывать
_INFO_PREFIX: Final = "_info_"

# Ключ, который выводится в шапке diff, а не в секции values_changed
_INFO_REPR_KEY: Final = "_info_repr"

# Таблица замен для get_stripped_key.
# Порядок важен: более специфичные правила должны идти раньше общих,
# иначе общее правило «съест» часть специфичного.
_KEY_REPLACEMENTS: Final[tuple[tuple[str, str], ...]] = (
    ("']['", "."),
    ("root['", ""),
    ("']", ""),
    ("]['", "]."),
    ("ma_keys.dk", "ma_keys->dk"),
    ("ma_keys._info_values__dk", "*ma_keys->dk"),
    ("ma_values.", "ma_values->"),
    ("ma_values->_info_values__", "*ma_values->"),
    ("ma_keys._info__dk_indices", "INFO: ma_keys->dk_indices"),
    ("ma_keys._info__dk_kind", "INFO: ma_keys->dk_kind"),
    ("_info_values__ob_item[", "*ob_item["),
)


def get_stripped_key(key: str) -> str:
    """Преобразовать ключ DeepDiff в читаемый вид.

    'root['ma_keys']['dk_kind']' -> 'ma_keys->dk_kind'

    Замены применяются по порядку из _KEY_REPLACEMENTS. Порядок важен:
    более специфичные правила идут раньше общих.
    """
    for old, new in _KEY_REPLACEMENTS:
        key = key.replace(old, new)
    return key


def is_info_key(key: str) -> bool:
    """Проверить, относится ли ключ к служебным _info_-полям."""
    stripped = get_stripped_key(key)
    bracket = stripped.find("[")
    last = stripped[:bracket] if bracket != -1 else stripped
    last = last.rsplit(".", 1)[-1]
    return last.startswith(_INFO_PREFIX) or stripped.startswith("INFO:")


def is_info_repr_key(key: str) -> bool:
    """Проверить, что ключ — это _info_repr (repr объекта)."""
    return get_stripped_key(key) == _INFO_REPR_KEY


def compute_key_width(keys: list[str], padding: int = _KEY_PADDING) -> int:
    """Вычислить ширину колонки ключей как max(len(stripped_key)) + padding."""
    if not keys:
        return 0
    return max(len(get_stripped_key(k)) for k in keys) + padding


def _sorted_by_stripped(keys: list[str]) -> list[str]:
    """Отсортировать ключи по stripped_key."""
    return sorted(keys, key=get_stripped_key)


def format_diff_value(key: str, value: Any) -> str:
    """Отформатировать значение для вывода в diff."""
    if value is None:
        return "NULL"

    str_mode = False
    for key_substr in _STR_KEY_SUBSTRS:
        if key_substr in key:
            str_mode = True
            break

    if str_mode:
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


def format_changed_row(key: str, data: dict, key_width: int) -> str:
    """Одна строка для values_changed / type_changes."""
    stripped = get_stripped_key(key)
    old = format_diff_value(stripped, data.get("old_value"))
    new = format_diff_value(stripped, data.get("new_value"))
    return f"  {stripped:{key_width}} {_cut_long_str(old, max_length=_VALUE_SLOT_WIDTH):>{_VALUE_SLOT_WIDTH}} => {_cut_long_str(new, max_length=_VALUE_SLOT_WIDTH)}"


def format_dict_item(key: str, data: Any, key_width: int) -> str:
    """Одна строка для iterable_item_added / iterable_item_removed."""
    stripped = get_stripped_key(key)
    return f"  {stripped:{key_width}} {format_diff_value(stripped, _cut_long_str(str(data), max_length=_NEW_VALUE_SLOT_WIDTH)):>{_VALUE_SLOT_WIDTH}}"


def format_plain_item(key: str) -> str:
    """Одна строка для dictionary_item_added."""
    return f"  {get_stripped_key(key)}"


def _extract_info_repr(diff: dict) -> tuple[str | None, str | None]:
    """Извлечь old_value/new_value для _info_repr из values_changed/type_changes.

    Возвращает (old_repr, new_repr) или (None, None), если _info_repr
    в diff нет.
    """
    for field in ("values_changed", "type_changes"):
        if field not in diff:
            continue
        for key, data in diff[field].items():
            if is_info_repr_key(key):
                return data.get("old_value"), data.get("new_value")
    return None, None


def _format_info_repr_header(old_repr: Any, new_repr: Any) -> list[str]:
    """Сформировать шапку diff: From/To для _info_repr."""
    parts: list[str] = []
    if old_repr is not None or new_repr is not None:
        old_str = (
            "NULL"
            if old_repr is None
            else _cut_long_str(str(old_repr), max_length=_MAX_REPR_WIDTH)
        )
        new_str = (
            "NULL"
            if new_repr is None
            else _cut_long_str(str(new_repr), max_length=_MAX_REPR_WIDTH)
        )
        parts.append(f"From: {old_str}")
        parts.append(f"To:   {new_str}")
        parts.append("")
    return parts


def _parse_values_changed(diff: dict, show_info: bool, key_width: int) -> list[str]:
    parts: list[str] = []

    items: list[tuple[str, dict]] = []
    for field in ("values_changed", "type_changes"):
        if field not in diff:
            continue
        for k, data in diff[field].items():
            # _info_repr выводится в шапке, а не в секции
            if is_info_repr_key(k):
                continue
            if not show_info and is_info_key(k):
                continue
            items.append((k, data))

    items.sort(key=lambda pair: get_stripped_key(pair[0]))
    for key, data in items:
        parts.append(format_changed_row(key, data, key_width))
    return parts


def _parse_iterable_items(
    diff: dict, diff_key: str, show_info: bool, key_width: int
) -> list[str]:
    parts: list[str] = []
    if diff_key in diff:
        keys = [k for k in diff[diff_key] if show_info or not is_info_key(k)]
        for key in _sorted_by_stripped(keys):
            parts.append(format_dict_item(key, diff[diff_key][key], key_width))
    return parts


def _parse_dictionary_items(diff: dict, show_info: bool) -> list[str]:
    parts: list[str] = []
    items = [
        item
        for item in diff.get("dictionary_item_added", [])
        if show_info or not is_info_key(item)
    ]
    for item in _sorted_by_stripped(items):
        parts.append(format_plain_item(item))
    return parts


def _collect_keys(diff: dict, show_info: bool) -> list[str]:
    """Собрать все ключи, которые попадут в вывод, с учётом show_info.

    _info_repr не включается: он выводится в шапке, а не в секции.
    """
    keys: list[str] = []

    for field in ("values_changed", "type_changes"):
        for key in diff.get(field, {}):
            if is_info_repr_key(key):
                continue
            if show_info or not is_info_key(key):
                keys.append(key)

    for field in ("iterable_item_added", "iterable_item_removed"):
        for key in diff.get(field, {}):
            if show_info or not is_info_key(key):
                keys.append(key)

    for item in diff.get("dictionary_item_added", []):
        if show_info or not is_info_key(item):
            keys.append(item)

    return keys


def format_diff(diff: dict, show_info: bool = False) -> str:
    """Отформатировать результат DeepDiff в человекочитаемый текст.

    В первых строках выводится From/To для _info_repr (если оно
    изменилось). Само _info_repr в секции values_changed не выводится.

    show_info=False (по умолчанию) скрывает остальные ключи, начинающиеся
    с '_info_'. show_info=True показывает их. Ключи внутри каждой секции
    сортируются по stripped_key.
    """
    parts: list[str] = []

    # Шапка: From/To для _info_repr
    old_repr, new_repr = _extract_info_repr(diff)
    parts.extend(_format_info_repr_header(old_repr, new_repr))

    key_width = compute_key_width(_collect_keys(diff, show_info))

    values_changed_parts = _parse_values_changed(diff, show_info, key_width)
    if values_changed_parts:
        parts.append("Values changed:")
        parts.extend(values_changed_parts)

    iterable_added_parts = _parse_iterable_items(
        diff, "iterable_item_added", show_info, key_width
    )
    if iterable_added_parts:
        parts.append("Iterable item added:")
        parts.extend(iterable_added_parts)

    dictionary_added_parts = _parse_dictionary_items(diff, show_info)
    if dictionary_added_parts:
        parts.append("Dictionary item added:")
        parts.extend(dictionary_added_parts)

    iterable_removed_parts = _parse_iterable_items(
        diff, "iterable_item_removed", show_info, key_width
    )
    if iterable_removed_parts:
        parts.append("Iterable item removed:")
        parts.extend(iterable_removed_parts)

    return "\n".join(parts)


def compare_states(
    old_state: dict, new_state: dict, show_info: bool = False
) -> tuple[str, dict[str, Any]]:
    """Сравнить два состояния и вернуть кортеж (formatted_diff, raw_diff).

    show_info=False (по умолчанию) скрывает ключи, начинающиеся с
    '_info_'. show_info=True показывает их.
    """
    raw_diff = DeepDiff(old_state, new_state)
    return format_diff(raw_diff, show_info), raw_diff
