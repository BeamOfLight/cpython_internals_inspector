from typing import Any, Final
from prettytable import PrettyTable


MAX_TABLE_VALUE_LEN: Final = 20
GREETING: Final = "cpython_internals_inspector"


def _get_greeting(obj: Any) -> str:
    return f"{GREETING}({type(obj).__name__}): {repr(obj)}"


def _cut_long_str(text: str, max_length: int = MAX_TABLE_VALUE_LEN) -> str:
    if len(text) > max_length:
        return text[: max_length - 3] + "..."
    return text


def _format_value(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return repr(value)


def _hex_format(number: int) -> str:
    if number is None:
        return "NULL"
    return f"0x{number & 0xFFFFFFFFFFFFFFFF:x}"


def _ptr_format(ptr: int) -> str:
    if ptr is None:
        return "NULL"
    if isinstance(ptr, int):
        return _hex_format(ptr)
    return repr(ptr)


def create_base_structure_table(
        title: str,
        src: dict,
        fields: list[str],
        comments: dict[str,str]) -> PrettyTable:
    table = PrettyTable(
        title=title,
        align="l",
        field_names=("type", "field", "value", "comment")
    )

    for field in fields:
        if field in src:
            value = _ptr_format(src[f"{field}_ptr"]) if f'{field}_ptr' in src else src[field]
            table.add_row((src[f"{field}_type"], field, value, comments.get(field, "")))
    return table
