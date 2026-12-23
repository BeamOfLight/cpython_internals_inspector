"""Форматирование данных, полученных из get_list_structure()."""

from typing import Any
from prettytable import PrettyTable

from ..structures import struct_list
from .. import utils
from .fmt_base import BaseFormatter


# ---------------------------------------------------------------------------
# Секции вывода
# ---------------------------------------------------------------------------


def _get_list_object_table(
    structure: struct_list.ListStructure, show_comments: bool = True
) -> PrettyTable:
    src = dict(structure)

    src["ob_item_table"] = ""
    ob_item_table_size = int(str(src["_info_item_tsize_ob_item"])) * int(
        str(src["allocated"])
    )
    src["_info_tsize_ob_item_table"] = ob_item_table_size

    comments = {
        "ob_refcnt": "Reference count of the tuple object.",
        "ob_type": "Pointer to the type object (PyTypeObject *).",
        "gc_head": ("Address of the PyGC_Head that precedes the object in memory"),
        "ob_size": "Number of items in the list (len of the list).",
        "allocated": (
            "Number of slots allocated in ob_item[]. ob_size <= allocated. "
            "Resize is triggered when ob_size == allocated."
        ),
        "ob_item": (
            "Array of PyObject * pointers with allocated slots. "
            "Only the first ob_size slots are in use; the rest are NULL."
        ),
    }

    table = utils._create_base_structure_table(
        title=f"{structure['_info_type']}object",
        src=src,
        fields=("ob_refcnt", "ob_type", "gc_head", "ob_size", "allocated", "ob_item"),
        comments=comments if show_comments else {},
        max_width={"comment": 40, "value": 15},
        extra_fields=["ob_item_table"],
        initial_size=ob_item_table_size,
    )
    return table


def _get_list_items_table_str(structure: struct_list.ListStructure) -> str:
    table_entries_cnt = PrettyTable(field_names=["n"])
    table_entries_struct = PrettyTable(
        title=f"{structure['_info_type_ob_item']}ob_item",
        align="l",
        field_names=["ptr"],
    )
    table_entries_extra = PrettyTable(field_names=["*ptr"])

    for idx in range(structure["allocated"]):
        if idx >= len(structure["ob_item"]):
            table_entries_cnt.add_row([idx])
            table_entries_struct.add_row([utils._hex_address_format(None)])
            table_entries_extra.add_row([""])
            continue

        ptr = structure["ob_item"][idx]
        value = structure["_info_values_ob_item"][idx]

        table_entries_cnt.add_row([idx])
        table_entries_struct.add_row([utils._hex_address_format(ptr)])
        table_entries_extra.add_row([utils._format_value(value)])

    return utils._join_tables(
        table_entries_cnt,
        table_entries_struct,
        table_entries_extra,
        separator="",
        offsets=[2, 0, 2],
    )


# ---------------------------------------------------------------------------
# Публичная точка входа
# ---------------------------------------------------------------------------


class ListFormatter(BaseFormatter[list[Any]]):
    """Форматтер отчёта для list-объектов."""

    _target_type = list

    def _get_report_parts(self) -> list[str]:
        return [
            str(_get_list_object_table(self._structure, self._show_comments)),
            _get_list_items_table_str(self._structure),
        ]
