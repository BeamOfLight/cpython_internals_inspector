"""Форматирование данных, полученных из get_tuple_structure()."""

from typing import Any
from prettytable import PrettyTable

from ..structures import struct_tuple
from .. import utils
from .fmt_base import BaseFormatter


# ---------------------------------------------------------------------------
# Секции вывода
# ---------------------------------------------------------------------------


def _get_tuple_object_table(
    structure: struct_tuple.TupleStructure, show_comments: bool = True
) -> PrettyTable:
    src = dict(structure)

    src["ob_item_table"] = ""
    ob_item_table_size = int(str(src["_info_item_tsize_ob_item"])) * int(
        str(src["ob_size"])
    )
    src["_info_tsize_ob_item_table"] = ob_item_table_size

    comments = {
        "ob_refcnt": "Reference count of the tuple object.",
        "ob_type": "Pointer to the type object (PyTypeObject *).",
        "gc_head": (
            "Address of the PyGC_Head that precedes the object in memory "
            "(NULL if the tuple is not tracked by the cyclic GC)."
        ),
        "ob_size": "Number of items in the tuple (len of the tuple).",
        "ob_item": (
            "Array of PyObject * pointers with ob_size slots. "
            "A tuple is immutable, so ob_size is fixed at creation "
            "and there is no separate allocated capacity."
        ),
    }

    table = utils._create_base_structure_table(
        title=f"{structure['_info_type']}object",
        src=src,
        fields=("ob_refcnt", "ob_type", "gc_head", "ob_size", "ob_item"),
        comments=comments if show_comments else {},
        max_width={"comment": 40, "value": 15},
        extra_fields=["ob_item_table"],
        initial_size=ob_item_table_size,
    )
    return table


def _get_tuple_items_table_str(structure: struct_tuple.TupleStructure) -> str:
    table_entries_cnt = PrettyTable(field_names=["n"])
    table_entries_struct = PrettyTable(
        title=f"{structure['_info_type_ob_item']}ob_item",
        align="l",
        field_names=["ptr"],
    )
    table_entries_extra = PrettyTable(field_names=["*ptr"])

    for idx in range(len(structure["ob_item"])):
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


class TupleFormatter(BaseFormatter[tuple[Any, ...]]):
    """Форматтер отчёта для tuple-объектов."""

    _target_type = tuple

    def _get_report_parts(self) -> list[str]:
        return [
            str(_get_tuple_object_table(self._structure, self._show_comments)),
            _get_tuple_items_table_str(self._structure),
        ]
