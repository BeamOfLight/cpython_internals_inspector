from typing import Any, Final, Iterable
from collections.abc import Mapping
from prettytable import PrettyTable
from .structures.struct_common import CommonFields
import sys


MAX_TABLE_VALUE_LEN: Final = 20


def _get_greeting(obj: Any, structure: CommonFields) -> str:
    parts = (
        f"type: {structure['_info_type_py']}",
        f"ptr: {_ptr_format(structure['_info_ptr'])}",
        f"repr: {structure['_info_repr']}",
        f"sys.getsizeof: {sys.getsizeof(obj)}",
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


def _add_row(
    table: PrettyTable,
    comments: dict[str, str],
    field: str,
    type_str: str = "",
    size: int | str = "",
    value: object = "",
    *,
    show_value: bool = True,
) -> None:
    row: list[object] = [field, type_str, size]
    if show_value:
        row.append(value)
    if comments:
        row.append(comments.get(field, ""))
    table.add_row(row)


def _create_base_structure_table(
    title: str,
    src: Mapping[str, object],
    fields: Iterable[str],
    comments: dict[str, str],
    max_width: dict[str, int] | None = None,
    extra_fields: list[str] | None = None,
    *,
    show_value: bool = True,
    show_total_size: bool = True,
    initial_size: int = 0,
) -> PrettyTable:

    field_names = ["field", "type", "size"]
    if show_value:
        field_names.append("value")
    if comments:
        field_names.append("comment")
    if not extra_fields:
        extra_fields = []

    table = PrettyTable(title=title, align="l", field_names=field_names)
    if max_width:
        table.max_width = max_width

    total_size = initial_size
    for field in fields:
        if f"_info_type__{field}" not in src:
            continue

        if f"_info_ptr__{field}" in src:
            value = _ptr_format(src[f"_info_ptr__{field}"])
        elif field in src:
            value = str(src[field])
        else:
            if show_value:
                continue
            value = ""

        raw_size = src.get(f"_info_tsize__{field}", 0)
        type_size = raw_size if isinstance(raw_size, int) else 0
        total_size += type_size

        _add_row(
            table,
            comments,
            field,
            str(src[f"_info_type__{field}"]),
            type_size,
            value,
            show_value=show_value,
        )

    # extra_fields + вычисленный base_struct_bytes — без мутации src
    extra_rows: list[tuple[str, str, str]] = []
    for extra_field in extra_fields:
        cutted_field_name = extra_field.removeprefix("_info__")
        bytes_field = f"_info_bytes__{cutted_field_name}"
        extra_rows.append(
            (
                f"{cutted_field_name}_bytes"
                if bytes_field in src
                else cutted_field_name,
                "" if bytes_field in src else str(src.get(extra_field, "")),
                str(src.get(bytes_field, "")),
            )
        )
    if initial_size > 0:
        extra_rows.append(
            (
                "base_struct_bytes",
                "",
                str(total_size - initial_size),
            )
        )

    table.add_divider()
    for field_name, value, size in extra_rows:
        size_arg: int | str = size if isinstance(size, (int, str)) else str(size)
        _add_row(
            table,
            comments,
            field_name,
            value=value,
            size=size_arg,
            show_value=show_value,
        )

    if show_total_size and total_size:
        table.add_divider()
        alignment = 0
        if total_size % 4:
            alignment = 4 + 4 * (total_size >> 2) - total_size
            _add_row(
                table,
                comments,
                "alignment",
                size=str(alignment),
                show_value=show_value,
            )
        _add_row(
            table,
            comments,
            "total_size",
            size=str(total_size + alignment),
            show_value=show_value,
        )

    return table


def _join_tables(
    *tables: PrettyTable,
    separator: str = " ",
    offsets: list[int] | None = None,
) -> str:
    """
    Функция позволяет располагать рядом несколько таблиц PrettyTable
    с опциональным вертикальным сдвигом каждой таблицы.

    Параметр offsets задаёт сдвиг каждой таблицы вниз на указанное
    число строк. Длина offsets должна совпадать с числом таблиц.
    Например, для трёх таблиц offsets=[2, 0, 2] означает, что первая
    и третья таблицы начинаются на 2 строки позже второй.

                      +--------------+
    +--------------+  |    title     |
    |    title     |  +------+-------+  +--------------+
    +------+-------+  | type | field |  |    title     |
    | type | field |  +------+-------+  +------+-------+
    +------+-------+  | a2   | b2    |  | type | field |
    | a    | b     |  | a3   | b3    |  +------+-------+
    | a    | b     |  | a4   | b4    |  | a    | b     |
    +------+-------+  | a    | b     |  | a    | b     |
                      +------+-------+  +------+-------+

    """
    if not tables:
        return ""

    n = len(tables)

    if offsets is None:
        offsets = [0] * n
    elif len(offsets) != n:
        raise ValueError(
            f"offsets length ({len(offsets)}) must match number of tables ({n})"
        )

    if any(offset < 0 for offset in offsets):
        raise ValueError("offsets must be non-negative")

    # Разбиваем каждую таблицу на строки и запоминаем её ширину
    # (максимальная длина строки в этой таблице).
    blocks: list[list[str]] = []
    widths: list[int] = []
    for table in tables:
        rows = str(table).split("\n")
        width = max(len(row) for row in rows)
        blocks.append(rows)
        widths.append(width)

    # Применяем сдвиг: добавляем сверху offset пустых строк ширины таблицы.
    shifted: list[list[str]] = []
    for block, width, offset in zip(blocks, widths, offsets):
        empty = " " * width
        shifted.append([empty] * offset + block)

    # Выравниваем все таблицы по высоте: короткие дополняются
    # пустыми строками, длина которых равна ширине этой таблицы.
    max_height = max(len(block) for block in shifted)
    padded: list[list[str]] = []
    for block, width in zip(shifted, widths):
        empty = " " * width
        padded.append(block + [empty] * (max_height - len(block)))

    # Склеиваем построчно: для каждой строки берём i-ю строку из каждой
    # таблицы и соединяем через separator.
    result: list[str] = []
    for row_idx in range(max_height):
        parts = [block[row_idx] for block in padded]
        result.append(separator.join(parts).rstrip())
    return "\n".join(result)
