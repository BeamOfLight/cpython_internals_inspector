"""Форматирование данных, полученных из get_tuple_structure()."""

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


def _get_tuple_items_table(structure: struct_tuple.TupleStructure) -> PrettyTable:
    table = PrettyTable(
        title=f"{structure['_info_type_ob_item']}ob_item",
        align="l",
        field_names=("n", "_info_ptr", "comment_value"),
    )

    for idx in range(len(structure["ob_item"])):
        ptr = structure["ob_item"][idx]
        value = structure["_info_values_ob_item"][idx]
        table.add_row(
            [
                idx,
                utils._hex_address_format(ptr),
                utils._format_value(value),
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
