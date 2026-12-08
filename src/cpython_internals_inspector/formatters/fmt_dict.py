"""Форматирование данных, полученных из get_structure()."""

from typing import Any, Final
from prettytable import PrettyTable
from ..structures import struct_dict
from .. import utils


MIN_COLUMN_HEIGHT: Final = 8

DKIX_EMPTY: Final = -1
DKIX_DUMMY: Final = -2

KIND_NAMES: Final[dict[int, str]] = {
    0: "GENERAL",
    1: "UNICODE",
    2: "SPLIT",
}

DK_ENTRIES_ELEM_TYPE_KEY: Final = "PyDictKeyEntry"
DK_ENTRIES_ELEM_TYPE_UNICODE: Final = "PyDictUnicodeEntry"

# ---------------------------------------------------------------------------
# Вспомогательные функции
# ---------------------------------------------------------------------------


def _kind_to_str(kind: int) -> str:
    return KIND_NAMES.get(kind, "UNKNOWN")


def _format_index_slot(val: int) -> str:
    if val == DKIX_EMPTY:
        return "EMPTY"
    if val == DKIX_DUMMY:
        return "DUMMY"
    return str(val)


# ---------------------------------------------------------------------------
# Секции вывода
# ---------------------------------------------------------------------------


def _getstruct_dict_object_table(structure: struct_dict.DictStructure) -> PrettyTable:
    table = utils.create_base_structure_table(
        title=f"{structure['_info_type']}object",
        src=structure,
        fields=("ma_used", "ma_keys", "ma_values"),
        comments={
            "ma_used": "Number of items in the dictionary.",
            "ma_keys": "Shared keys/indices/entries table.",
            "ma_values": "Per-instance values for split dicts, NULL for combined.",
        },
    )
    return table


def _getstruct_dict_keys_object_table(
    structure: struct_dict.DictStructure, keys: struct_dict.MaKeys
) -> PrettyTable:
    kind = _kind_to_str(keys["dk_kind"])
    dk_size = 1 << keys["dk_log2_size"]
    dk_size_in_bytes = 1 << keys["dk_log2_index_bytes"]

    table = utils.create_base_structure_table(
        title=f"{structure['ma_keys_type']}ma_keys",
        src=keys,
        fields=(
            "dk_refcnt",
            "dk_log2_size",
            "dk_log2_index_bytes",
            "dk_kind",
            "dk_version",
            "dk_usable",
            "dk_nentries",
            "dk_indices",
        ),
        comments={
            "dk_refcnt": "How many dicts currently share this keys object.",
            "dk_log2_size": (
                f"Logarithmic size of the hash table (dk_indices). Size = {dk_size}"
            ),
            "dk_log2_index_bytes": (
                "Logarithmic size of the hash table (dk_indices) by bytes."
                f" Size = {dk_size_in_bytes}"
            ),
            "dk_kind": f"Kind of keys: {kind}",
            "dk_version": "Version number. Reset to 0 by any modification to keys.",
            "dk_usable": "Number of usable entries in dk_entries.",
            "dk_nentries": "Number of used entries in dk_entries.",
            "dk_indices": "\n".join(
                [
                    "Actual hash table of dk_size entries. It holds indices",
                    "in dk_entries, or DKIX_EMPTY(-1) or DKIX_DUMMY(-2)",
                    "PyDictKeyEntry or PyDictUnicodeEntry dk_entries[] array follows",
                ]
            ),
        },
    )
    return table


def _getstruct_dict_key_indices_table(keys: struct_dict.MaKeys) -> PrettyTable:
    dk_size = 1 << keys["dk_log2_size"]
    indices = list(keys["dk_indices"])
    dk_indices_elem_type = keys["dk_indices_elem_type"]

    rows_per_column = 1
    if dk_size > 1:
        rows_per_column = max(MIN_COLUMN_HEIGHT, dk_size >> 2)
    columns_cnt = (dk_size + rows_per_column - 1) // rows_per_column

    table = PrettyTable(title=f"{dk_indices_elem_type}[] dk_indices")
    headers: list[str] = []
    for c in range(columns_cnt):
        headers += [f"n_{c}", f"slot_{c}"]
    table.field_names = headers
    table.align = "l"

    for row_idx in range(rows_per_column):
        row: list[str] = []
        for col_idx in range(columns_cnt):
            idx = col_idx * rows_per_column + row_idx
            row += [str(idx), _format_index_slot(indices[idx])]
        table.add_row(row)

    return table


def _entries_field_names(dk_entries_elem_type: str) -> list[str]:
    fields = ["n", "me_key", "me_value", "comment_key", "comment_value"]
    if dk_entries_elem_type == DK_ENTRIES_ELEM_TYPE_KEY:
        fields.insert(1, "hash")
    elif dk_entries_elem_type == DK_ENTRIES_ELEM_TYPE_UNICODE:
        fields.append("comment_hash")
    else:
        raise RuntimeError(f"Unknown dk_entries_elem_type: {dk_entries_elem_type}")
    return fields


def _entry_row(
    i: int, entry: struct_dict.Entry, dk_entries_elem_type: str
) -> list[Any]:
    me_key = utils._hex_format(entry.get("me_key"))
    me_value = utils._hex_format(entry.get("me_value"))
    comment_key = utils._cut_long_str(utils._format_value(entry.get("key")))
    comment_value = utils._cut_long_str(utils._format_value(entry.get("value")))

    if dk_entries_elem_type == DK_ENTRIES_ELEM_TYPE_KEY:
        return [
            i,
            utils._hex_format(entry["hash"]),
            me_key,
            me_value,
            comment_key,
            comment_value,
        ]

    if dk_entries_elem_type == DK_ENTRIES_ELEM_TYPE_UNICODE:
        comment_hash = utils._hex_format(hash(entry.get("key")))
        return [i, me_key, me_value, comment_key, comment_value, comment_hash]

    raise RuntimeError(f"Unknown dk_entries_elem_type: {dk_entries_elem_type}")


def _getstruct_dict_key_entries_table(keys: struct_dict.MaKeys) -> PrettyTable:
    dk_entries_elem_type = keys["dk_entries_elem_type"]
    table = PrettyTable(
        title=f"{dk_entries_elem_type}[] dk_entries",
        field_names=_entries_field_names(dk_entries_elem_type),
    )

    empty_row_len = len(table.field_names) - 1
    for i, entry in enumerate(keys["dk_entries"]):
        if entry is None:
            table.add_row([i] + [""] * empty_row_len)
        else:
            table.add_row(_entry_row(i, entry, dk_entries_elem_type))

    return table


def _getstruct_dict_values_object_table(
    structure: struct_dict.DictStructure, ma_values: struct_dict.MaValues
) -> PrettyTable:
    table = utils.create_base_structure_table(
        title=f"{structure['ma_values_type']}ma_values",
        src=ma_values,
        fields=("capacity", "size", "embedded", "valid", "values"),
        comments={
            "capacity": "Maximum number of values this array can hold.",
            "size": "Number of values actually in use (<= capacity).",
            "embedded": "1 if values[] is inline in this block, 0 if separate. ",
            "valid": "1 if the values array is in a consistent state.",
            "values": "Flexible array of value pointers (values[0..size-1]).",
        },
    )
    return table


def _getstruct_dict_values_table(
    ma_values: struct_dict.MaValues, dk_nentries: int
) -> PrettyTable:
    table = PrettyTable(
        title=f"{ma_values['values_type']}values",
        field_names=("n", "value", "comment_value"),
    )

    values_cnt = dk_nentries
    if "size" in ma_values:
        values_cnt = ma_values["size"]

    for i in range(values_cnt):
        item = ma_values["values"][i]
        table.add_row(
            [
                i,
                utils._hex_format(item["ptr"]),
                utils._format_value(item["value"]),
            ]
        )

    return table


# ---------------------------------------------------------------------------
# Публичная точка входа
# ---------------------------------------------------------------------------


def inspect_dict(structure: struct_dict.DictStructure) -> str:
    """Сформировать человекочитаемый отчёт из словаря get_structure()."""
    ma_keys = structure["ma_keys"]
    ma_values = structure.get("ma_values")

    parts = [
        utils._get_greeting(structure),
        str(_getstruct_dict_object_table(structure)),
        str(_getstruct_dict_keys_object_table(structure, ma_keys)),
        str(_getstruct_dict_key_indices_table(ma_keys)),
        str(_getstruct_dict_key_entries_table(ma_keys)),
    ]
    if ma_values:
        dk_nentries = ma_keys["dk_nentries"]
        parts.extend(
            [
                str(_getstruct_dict_values_object_table(structure, ma_values)),
                str(_getstruct_dict_values_table(ma_values, dk_nentries)),
            ]
        )

    return "\n\n".join(parts)
