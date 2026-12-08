"""Форматирование данных, полученных из get_list_structure()."""

from collections.abc import Mapping

from prettytable import PrettyTable

from ..structures import struct_list
from .. import utils


# ---------------------------------------------------------------------------
# Секции вывода
# ---------------------------------------------------------------------------


def _get_list_object_table(structure: struct_list.ListStructure) -> PrettyTable:
    src = dict(structure)
    table = utils.create_base_structure_table(
        title=f"{structure['_info_type']}object",
        src=src,
        fields=("ob_size", "allocated", "ob_item"),
        comments={
            "ob_size": "Number of items in the list (len of the list).",
            "allocated": "\n".join(
                [
                    "Number of slots allocated in ob_item[]. ob_size <= allocated.",
                    "Resize is triggered when ob_size == allocated.",
                ]
            ),
            "ob_item": "\n".join(
                [
                    "Array of PyObject * pointers with allocated slots. ",
                    "Only the first ob_size slots are in use; the rest are NULL.",
                ]
            ),
        },
    )
    return table


def _format_list_item_value(item: Mapping[str, object]) -> str:
    """Элемент ob_item[]: NULL — пусто, иначе repr значения."""
    value = item.get("value")
    if value is None:
        return "NULL"
    return utils._cut_long_str(utils._format_value(value))


def _get_list_items_table(structure: struct_list.ListStructure) -> PrettyTable:
    table = PrettyTable(
        title=f"{structure['ob_item_type']}ob_item",
        align="l",
        field_names=("n", "_info_ptr", "comment_value"),
    )

    for idx in range(structure["allocated"]):
        if idx >= len(structure["ob_item"]):
            table.add_row([idx, utils._hex_format(None), ""])
            continue

        item = structure["ob_item"][idx]
        if item.get("value") is None:
            ptr = utils._hex_format(item.get("_info_ptr"))
            table.add_row([idx, ptr, ""])
        else:
            table.add_row(
                [
                    idx,
                    utils._hex_format(item.get("_info_ptr")),
                    _format_list_item_value(item),
                ]
            )

    return table


# ---------------------------------------------------------------------------
# Публичная точка входа
# ---------------------------------------------------------------------------


def inspect_list(structure: struct_list.ListStructure) -> str:
    """Сформировать человекочитаемый отчёт из словаря get_list_structure()."""
    parts = [
        utils._get_greeting(structure),
        str(_get_list_object_table(structure)),
        str(_get_list_items_table(structure)),
    ]
    return "\n\n".join(parts)
