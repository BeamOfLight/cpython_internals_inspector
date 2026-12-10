"""Форматирование данных, полученных из get_struct_seture()."""

from prettytable import PrettyTable

from ..structures import struct_set
from .. import utils

# ---------------------------------------------------------------------------
# Секции вывода
# ---------------------------------------------------------------------------


def _get_set_object_table(structure: struct_set.SetStructure) -> PrettyTable:
    src = dict(structure)
    src["hash"] = utils._hex_format(src["hash"])
    src["mask"] = utils._hex_format(src["mask"])
    table = utils.create_base_structure_table(
        title=f"{structure['_info_type']}object",
        src=src,
        fields=("fill", "used", "mask", "hash", "finger", "table", "smalltable"),
        comments={
            "fill": "\n".join(
                (
                    "Number of filled slots (active + dummy). ",
                    "Resize is triggered when fill > mask/2.",
                )
            ),
            "used": "Number of active entries (len of the set).",
            "mask": "Mask for table index: idx = hash & mask.",
            "hash": "\n".join(
                (
                    "Cached hash of the frozenset (-1 if not yet computed). ",
                    "For a regular set this field is not used.",
                )
            ),
            "finger": "Search finger: starting index for the next lookup.",
            "table": "\n".join(
                (
                    "Hash table with mask+1 entries. Entries are setentry ",
                    "{key, hash}. key == NULL means empty slot, ",
                    "key == _PySet_Dummy means deleted slot.",
                )
            ),
            "smalltable": "\n".join(
                (
                    "The table points to a fixed-size smalltable for small tables",
                    "or to additional malloc'ed memory for bigger tables.",
                    "The table pointer is never NULL which saves us from repeated",
                    "runtime null-tests.",
                )
            ),
        },
    )
    return table


def _get_set_table(
    structure: struct_set.SetStructure, is_smalltable=False
) -> PrettyTable:
    if is_smalltable:
        table_name = "smalltable"
        table_structure = structure["smalltable"]
        table_values = structure["_info_values_smalltable"]
    else:
        table_name = "table"
        table_structure = structure["table"]
        table_values = structure["_info_values_table"]

    table = PrettyTable(
        title=f"{structure['_info_type_table']}{table_name}",
        align="l",
        field_names=("n", "hash", "key", "*key"),
    )

    for idx, entry in enumerate(table_structure):
        table.add_row(
            [
                idx,
                utils._hex_format(entry.get("hash")),
                utils._hex_address_format(entry.get("key")),
                utils._cut_long_str(utils._format_value(table_values[idx])),
            ]
        )

    return table


# ---------------------------------------------------------------------------
# Публичная точка входа
# ---------------------------------------------------------------------------


def inspect_set(structure: struct_set.SetStructure) -> str:
    """Сформировать человекочитаемый отчёт из словаря get_struct_seture()."""
    parts = [
        utils._get_greeting(structure),
        str(_get_set_object_table(structure)),
        str(_get_set_table(structure, is_smalltable=True)),
    ]

    if structure["_info_ptr_smalltable"] != structure["_info_ptr_table"]:
        parts.append(str(_get_set_table(structure)))
    return "\n\n".join(parts)
