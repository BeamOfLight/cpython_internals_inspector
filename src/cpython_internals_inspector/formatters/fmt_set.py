"""Форматирование данных, полученных из get_struct_seture()."""

from typing import Any
from prettytable import PrettyTable

from ..structures import struct_set
from .. import utils
from .fmt_base import BaseFormatter

# ---------------------------------------------------------------------------
# Секции вывода
# ---------------------------------------------------------------------------


def _get_set_object_table(
    structure: struct_set.SetStructure, show_comments: bool = True
) -> PrettyTable:
    src = dict(structure)
    src["hash"] = utils._hex_format(src["hash"])
    src["mask"] = utils._hex_format(src["mask"])

    comments = {
        "ob_refcnt": "Reference count of the tuple object.",
        "ob_type": "Pointer to the type object (PyTypeObject *).",
        "gc_head": ("Address of the PyGC_Head that precedes the object in memory"),
        "fill": (
            "Number of filled slots (active + dummy). "
            "Resize is triggered when fill > mask/2."
        ),
        "used": "Number of active entries (len of the set).",
        "mask": "Mask for table index: idx = hash & mask.",
        "hash": (
            "Cached hash of the frozenset (-1 if not yet computed). "
            "For a regular set this field is not used."
        ),
        "finger": "Search finger: starting index for the next lookup.",
        "table": (
            "Hash table with mask+1 entries. Entries are setentry "
            "{key, hash}. key == NULL means empty slot, "
            "key == _PySet_Dummy means deleted slot."
        ),
        "smalltable": (
            "The table points to a fixed-size smalltable for small tables "
            "or to additional malloc'ed memory for bigger tables. "
            "The table pointer is never NULL which saves us from repeated "
            "runtime null-tests."
        ),
        "weakreflist": (
            "List of weak references to the object (NULL if none). "
            "Used by weakref.ref / weakref.WeakSet."
        ),
    }

    table = utils._create_base_structure_table(
        title=f"{structure['_info_type']}object",
        src=src,
        fields=(
            "ob_refcnt",
            "ob_type",
            "gc_head",
            "fill",
            "used",
            "mask",
            "hash",
            "finger",
            "table",
            "smalltable",
            "weakreflist",
        ),
        comments=comments if show_comments else {},
        max_width={"comment": 40, "value": 15},
        extra_fields=["_info_bytes__table"],
        initial_size=int(str(src["_info_bytes__table"])),
    )
    return table


def _get_set_item_struct_table(
    structure: struct_set.SetStructure,
    show_comments: bool = True,
) -> PrettyTable:
    item_struct = structure["_info_item_struct__setentry"]

    comments = {
        "hash": "Cached hash of the key.",
        "key": "Pointer to the key object.",
    }

    table = utils._create_base_structure_table(
        title=item_struct["_info_type"],
        src=item_struct,
        fields=("hash", "key"),
        comments=comments if show_comments else {},
        max_width={"comment": 50},
        show_value=False,
    )
    return table


def _get_set_table_str(structure: struct_set.SetStructure, is_smalltable=False) -> str:
    if is_smalltable:
        table_name = "smalltable"
        table_structure = structure["smalltable"]
        table_values = structure["_info_values__smalltable"]
    else:
        table_name = "table"
        table_structure = structure["table"]
        table_values = structure["_info_values__table"]

    table_entries_cnt = PrettyTable(field_names=["n"])
    table_entries_struct = PrettyTable(
        title=f"{structure['_info_type__table']}{table_name}",
        align="l",
        field_names=("hash", "key"),
    )
    table_entries_extra = PrettyTable(field_names=["*key"])

    for idx, entry in enumerate(table_structure):
        table_entries_cnt.add_row([idx])
        table_entries_struct.add_row(
            [
                utils._hex_format(entry.get("hash")),
                utils._hex_address_format(entry.get("key")),
            ]
        )
        table_entries_extra.add_row(
            [utils._cut_long_str(utils._format_value(table_values[idx]))]
        )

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


class SetFormatter(BaseFormatter[set[Any] | frozenset[Any]]):
    """Форматтер отчёта для set/frozenset-объектов."""

    _target_type = set | frozenset

    def _get_report_parts(self) -> list[str]:
        parts = [
            str(_get_set_object_table(self._structure, self._show_comments)),
            str(_get_set_item_struct_table(self._structure, self._show_comments)),
            _get_set_table_str(self._structure, is_smalltable=True),
        ]

        if (
            self._structure["_info_ptr__smalltable"]
            != self._structure["_info_ptr__table"]
        ):
            parts.append(_get_set_table_str(self._structure))
        return parts
