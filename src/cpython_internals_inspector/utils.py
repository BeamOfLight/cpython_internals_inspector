from typing import Any, Final, Iterable
from itertools import zip_longest
from collections.abc import Mapping
from prettytable import PrettyTable
from .structures.struct_common import CommonFields


MAX_TABLE_VALUE_LEN: Final = 20


def _get_greeting(structure: CommonFields) -> str:
    parts = (
        f"type: {structure['_info_type_py']}",
        f"ptr: {_ptr_format(structure['_info_ptr'])}",
        f"repr: {structure['_info_repr']}",
    )
    return "\n".join(parts)


def _cut_long_str(text: str, max_length: int = MAX_TABLE_VALUE_LEN) -> str:
    if len(text) > max_length:
        return text[: max_length - 3] + "..."
    return text


def _format_value(value: Any, default: str = "") -> str:
    if value is None:
        return default
    if isinstance(value, str):
        return value
    return repr(value)


def _hex_format(number: Any, default: str = "") -> str:
    if number is None:
        return default
    if not isinstance(number, int):
        raise ValueError(
            f"An integer is expected: {number}. Current type: {type(number)}"
        )
    return f"{number:#x}"


def _hex_address_format(number: Any) -> str:
    if number is None:
        return "NULL"
    if not isinstance(number, int):
        raise ValueError(
            f"An integer is expected: {number}. Current type: {type(number)}"
        )
    return f"0x{number & 0xFFFFFFFFFFFFFFFF:x}"


def _ptr_format(ptr: Any) -> str:
    if ptr is None:
        return "NULL"
    if isinstance(ptr, int):
        return _hex_address_format(ptr)
    if isinstance(ptr, str) and ptr.isdigit():
        return _hex_address_format(int(ptr))
    return repr(ptr)


def create_base_structure_table(
    title: str,
    src: Mapping[str, object],
    fields: Iterable[str],
    comments: dict[str, str],
    max_width: dict[str, int] | None = None,
) -> PrettyTable:
    table = PrettyTable(
        title=title, align="l", field_names=("type", "field", "value", "comment")
    )
    if max_width:
        table.max_width = max_width

    for field in fields:
        if f"_info_type_{field}" not in src:
            continue

        if f"_info_ptr_{field}" in src:
            value = _ptr_format(src[f"_info_ptr_{field}"])
        elif field in src:
            value = str(src[field])
        else:
            continue

        table.add_row(
            [src[f"_info_type_{field}"], field, value, comments.get(field, "")]
        )
    return table


def join_tables(table1: PrettyTable, table2: PrettyTable, separator: str = " ") -> str:
    """
    Функция позволяет располагать рядом несколько таблиц PrettyTable
    +--------------------------------+ +--------------------------------+
    |             title              | |             title              |
    +------+-------+-------+---------+ +------+-------+-------+---------+
    | type | field | value | comment | | type | field | value | comment |
    +------+-------+-------+---------+ +------+-------+-------+---------+
    | a    | b     | c     | d       | | a2   | b2    | c2    | d2      |
    | a    | b     | c     | d       | | a3   | b3    | c3    | d3      |
    +------+-------+-------+---------+ | a4   | b4    | c4    | d4      |
                                       | a    | b     | c     | d       |
                                       +------+-------+-------+---------+
    """
    rows1 = str(table1).split("\n")
    rows2 = str(table2).split("\n")
    fillvalue = " " * len(rows1[0])
    data = zip_longest(rows1, rows2, fillvalue=fillvalue)
    return "\n".join([separator.join(row_items) for row_items in data])
