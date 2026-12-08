"""Форматирование данных, полученных из get_tuple_structure()."""

from collections.abc import Mapping

from prettytable import PrettyTable

from ..structures import struct_tuple
from .. import utils


# ---------------------------------------------------------------------------
# Секции вывода
# ---------------------------------------------------------------------------


def _get_tuple_object_table(structure: struct_tuple.TupleStructure) -> PrettyTable:
    src = dict(structure)
    table = utils.create_base_structure_table(
        title=f"{structure['_info_type']}object",
        src=src,
        fields=("ob_size", "ob_item"),
        comments={
            "ob_size": "Number of items in the tuple (len of the tuple).",
            "ob_item": "\n".join(
                [
                    "Array of PyObject * pointers with ob_size slots. ",
                    "A tuple is immutable, so ob_size is fixed at creation ",
                    "and there is no separate allocated capacity.",
                ]
            ),
        },
    )
    return table


def _format_tuple_item_value(item: Mapping[str, object]) -> str:
    """Элемент ob_item[]: NULL — пусто, иначе repr значения."""
    value = item.get("value")
    if value is None:
        return "NULL"
    return utils._cut_long_str(utils._format_value(value))


def _get_tuple_items_table(structure: struct_tuple.TupleStructure) -> PrettyTable:
    table = PrettyTable(
        title=f"{structure['ob_item_type']}ob_item",
        align="l",
        field_names=("n", "_info_ptr", "comment_value"),
    )

    for idx, item in enumerate(structure["ob_item"]):
        if item.get("value") is None:
            ptr = utils._hex_format(item.get("_info_ptr"))
            table.add_row([idx, ptr, ""])
        else:
            table.add_row(
                [
                    idx,
                    utils._hex_format(item.get("_info_ptr")),
                    _format_tuple_item_value(item),
                ]
            )

    return table


# ---------------------------------------------------------------------------
# Публичная точка входа
# ---------------------------------------------------------------------------


def inspect_tuple(structure: struct_tuple.TupleStructure) -> str:
    """Сформировать человекочитаемый отчёт из словаря get_tuple_structure()."""
    parts = [
        utils._get_greeting(structure),
        str(_get_tuple_object_table(structure)),
        str(_get_tuple_items_table(structure)),
    ]
    return "\n\n".join(parts)
