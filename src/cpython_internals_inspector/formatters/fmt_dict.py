"""Форматирование данных, полученных из get_structure()."""

from typing import Any, Final

from prettytable import PrettyTable

from ..structures import struct_dict
from .. import utils
from .fmt_base import BaseFormatter


MIN_COLUMN_HEIGHT: Final = 8

DK_ENTRIES_ELEM_TYPE_KEY: Final = "PyDictKeyEntry"
DK_ENTRIES_ELEM_TYPE_UNICODE: Final = "PyDictUnicodeEntry"

# ---------------------------------------------------------------------------
# Секции вывода
# ---------------------------------------------------------------------------


def _getstruct_dict_object_table(
    structure: struct_dict.DictStructure, show_comments: bool = True
) -> PrettyTable:
    comments = {
        "ob_refcnt": "Reference count of the tuple object.",
        "ob_type": "Pointer to the type object (PyTypeObject *).",
        "gc_head": ("Address of the PyGC_Head that precedes the object in memory"),
        "ma_used": "Number of items in the dictionary.",
        "_ma_watcher_tag": (
            "Watcher tag (PEP 669, 3.12+). Used by the monitoring API "
            "to detect dictionary mutations."
        ),
        "ma_version_tag": (
            "Version tag (3.11–3.12, removed in 3.13). "
            "Incremented on every dictionary mutation; used by "
            "the old monitoring/versioning API."
        ),
        "ma_keys": "Shared keys/indices/entries table.",
        "ma_values": "Per-instance values for split dicts, NULL for combined.",
    }

    src = dict(structure)

    # Полные размеры ma_keys / ma_values — в initial_size,
    # чтобы total_size совпал с sys.getsizeof(obj).
    initial_size = int(structure["_info_tsize_ma_keys_struct"]) + int(
        structure["_info_tsize_ma_values_struct"]
    )

    table = utils._create_base_structure_table(
        title=f"{structure['_info_type']}object",
        src=src,
        fields=(
            "ob_refcnt",
            "ob_type",
            "gc_head",
            "ma_used",
            "_ma_watcher_tag",
            "ma_version_tag",
            "ma_keys",
            "ma_values",
        ),
        comments=comments if show_comments else {},
        max_width={
            "comment": 30,
            "value": 15 + 15 * (1 - int(show_comments)),
        },
        initial_size=initial_size,
        extra_fields=[
            "_info_ma_keys_struct",
            "_info_ma_values_struct",
        ],
    )
    return table


def _getstruct_dict_keys_object_table(
    structure: struct_dict.DictStructure,
    keys: struct_dict.MaKeys,
    show_comments: bool = True,
) -> PrettyTable:
    src = dict(keys)

    comments = {
        "dk_refcnt": "How many dicts currently share this keys object.",
        "dk_log2_size": ("Logarithmic size of the hash table (dk_indices)."),
        "dk_log2_index_bytes": (
            "Logarithmic size of the hash table (dk_indices) by bytes."
        ),
        "dk_kind": "Kind of keys: 0 / 1 / 2",
        "dk_version": "Version number. Reset to 0 by any modification to keys.",
        "dk_usable": "Number of usable entries in dk_entries.",
        "dk_nentries": "Number of used entries in dk_entries.",
        "dk_indices": (
            "Actual hash table of dk_size entries. It holds indices "
            "in dk_entries, or DKIX_EMPTY(-1) or DKIX_DUMMY(-2). "
            "PyDictKeyEntry or PyDictUnicodeEntry dk_entries[] array follows"
        ),
        "_info_dk_indices_elem_size": "Size of an element in bytes within the dk_indices array",
        "_info_dk_kind": "Text version of dk_kind: GENERAL / UNICODE / SPLIT",
        "_info_dk_size": "1 << dk_log2_size",
        "_info_dk_index_bytes": "1 << dk_log2_index_bytes",
    }

    table = utils._create_base_structure_table(
        title=f"{structure['_info_type_ma_keys']}ma_keys",
        src=src,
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
        comments=comments if show_comments else {},
        max_width={
            "comment": 30,
            "field": 20 + 15 * (1 - int(show_comments)),
            "value": 14 + 15 * (1 - int(show_comments)),
        },
        extra_fields=[
            "_info_dk_indices_elem_size",
            "_info_dk_kind",
            "_info_dk_size",
            "_info_dk_index_bytes",
        ],
        show_total_size=int(str(src["dk_log2_size"])) > 1,
    )
    return table


def _getstruct_dict_key_indices_table_str(keys: struct_dict.MaKeys) -> str:
    dk_size = 1 << keys["dk_log2_size"]
    labels = keys["_info_dk_indices"]
    dk_indices_elem_type = keys["_info_dk_indices_elem_type"]

    rows_per_table = 1
    if dk_size > 1:
        rows_per_table = max(MIN_COLUMN_HEIGHT, dk_size >> 2)
    tables_groups_cnt = (dk_size + rows_per_table - 1) // rows_per_table

    table_groups = []
    offsets = []
    for table_idx in range(tables_groups_cnt):
        table_indices_n = PrettyTable(field_names=["n"])
        table_indices_struct = PrettyTable(
            title=f"{dk_indices_elem_type}[]\ndk_indices", field_names=["ix"], align="l"
        )

        for row_idx in range(rows_per_table):
            idx = table_idx * rows_per_table + row_idx
            table_indices_n.add_row([idx])
            table_indices_struct.add_row([labels[idx]])
        table_groups.extend([table_indices_n, table_indices_struct])
        offsets.extend([3, 0])

    return utils._join_tables(
        *table_groups,
        separator="",
        offsets=offsets,
    )


def _entries_struct_field_names(dk_entries_elem_type: str) -> list[str]:
    if dk_entries_elem_type == DK_ENTRIES_ELEM_TYPE_KEY:
        return ["me_hash", "me_key", "me_value"]
    elif dk_entries_elem_type == DK_ENTRIES_ELEM_TYPE_UNICODE:
        return ["me_key", "me_value"]
    else:
        raise RuntimeError(f"Unknown dk_entries_elem_type: {dk_entries_elem_type}")


def _entries_extra_field_names(dk_entries_elem_type: str) -> list[str]:
    if dk_entries_elem_type == DK_ENTRIES_ELEM_TYPE_KEY:
        return ["*me_key", "*me_value"]
    elif dk_entries_elem_type == DK_ENTRIES_ELEM_TYPE_UNICODE:
        return ["*me_key", "*me_value", "hash_from_key"]
    else:
        raise RuntimeError(f"Unknown dk_entries_elem_type: {dk_entries_elem_type}")


def _entry_struct_row(
    entry: struct_dict.Entry | None,
    dk_entries_elem_type: str,
) -> list[Any]:
    if dk_entries_elem_type not in (
        DK_ENTRIES_ELEM_TYPE_KEY,
        DK_ENTRIES_ELEM_TYPE_UNICODE,
    ):
        raise RuntimeError(f"Unknown dk_entries_elem_type: {dk_entries_elem_type}")
    if entry is None:
        return [""] * len(_entries_struct_field_names(dk_entries_elem_type))

    me_key = utils._hex_address_format(entry.get("me_key"))
    me_value = utils._hex_address_format(entry.get("me_value"))

    if dk_entries_elem_type == DK_ENTRIES_ELEM_TYPE_KEY:
        return [
            utils._hex_format(entry["me_hash"]),
            me_key,
            me_value,
        ]

    # DK_ENTRIES_ELEM_TYPE_UNICODE
    return [me_key, me_value]


def _entry_extra_row(
    entry: struct_dict.Entry | None,
    value_entry: struct_dict.EntryValue | None,
    dk_entries_elem_type: str,
) -> list[Any]:
    if dk_entries_elem_type not in (
        DK_ENTRIES_ELEM_TYPE_KEY,
        DK_ENTRIES_ELEM_TYPE_UNICODE,
    ):
        raise RuntimeError(f"Unknown dk_entries_elem_type: {dk_entries_elem_type}")
    if entry is None:
        return [""] * len(_entries_extra_field_names(dk_entries_elem_type))

    if value_entry is None:
        comment_key = ""
        comment_value = ""
    else:
        comment_key = utils._cut_long_str(
            utils._format_value(value_entry.get("me_key"))
        )
        comment_value = utils._cut_long_str(
            utils._format_value(value_entry.get("me_value"))
        )

    if dk_entries_elem_type == DK_ENTRIES_ELEM_TYPE_KEY:
        return [
            comment_key,
            comment_value,
        ]

    # DK_ENTRIES_ELEM_TYPE_UNICODE
    key_obj = value_entry.get("me_key") if value_entry else None
    hash_from_key = utils._hex_format(hash(key_obj)) if key_obj is not None else ""
    return [comment_key, comment_value, hash_from_key]


def _getstruct_dict_item_struct_table(
    keys: struct_dict.MaKeys,
    show_comments: bool = True,
) -> PrettyTable:
    item_struct = keys["_info_item_struct_dk_entries"]
    item_type = item_struct["_info_type"]

    comments = {
        "me_hash": "Cached hash of the key (PyDictKeyEntry only).",
        "me_key": "Pointer to the key object.",
        "me_value": "Pointer to the value object.",
    }

    fields: tuple[str, ...] = ("me_key", "me_value")
    if "_info_type_me_hash" in item_struct:
        fields = ("me_hash", "me_key", "me_value")

    table = utils._create_base_structure_table(
        title=item_type,
        src=item_struct,
        fields=fields,
        comments=comments if show_comments else {},
        max_width={"comment": 50},
        show_value=False,
    )
    return table


def _getstruct_dict_key_entries_table_str(keys: struct_dict.MaKeys) -> str:
    dk_entries_elem_type = keys["_info_item_struct_dk_entries"]["_info_type"]
    table_entries_cnt = PrettyTable(field_names=["n"])
    table_entries_struct = PrettyTable(
        title=f"{dk_entries_elem_type}[] dk_entries",
        field_names=_entries_struct_field_names(dk_entries_elem_type),
    )
    table_entries_extra = PrettyTable(
        field_names=_entries_extra_field_names(dk_entries_elem_type),
    )

    entries = keys["dk_entries"]
    values = keys["_info_values_dk_entries"]
    for i, (entry, value_entry) in enumerate(zip(entries, values)):
        table_entries_cnt.add_row([i])
        table_entries_struct.add_row(_entry_struct_row(entry, dk_entries_elem_type))
        table_entries_extra.add_row(
            _entry_extra_row(entry, value_entry, dk_entries_elem_type)
        )

    return utils._join_tables(
        table_entries_cnt,
        table_entries_struct,
        table_entries_extra,
        separator="",
        offsets=[2, 0, 2],
    )


def _getstruct_dict_values_object_table(
    structure: struct_dict.DictStructure,
    ma_values: struct_dict.MaValues,
    show_comments: bool = True,
) -> PrettyTable:
    src = dict(ma_values)

    comments = {
        "capacity": "Maximum number of values this array can hold.",
        "size": "Number of values actually in use (<= capacity).",
        "embedded": "1 if values[] is inline in this block, 0 if separate. ",
        "valid": "1 if the values array is in a consistent state.",
        "values": "Flexible array of value pointers (values[0..size-1]).",
        "ma_values_struct": ("Full size of the PyDictValues: header + values[]."),
    }

    table = utils._create_base_structure_table(
        title=f"{structure['_info_type_ma_values']}ma_values",
        src=src,
        fields=("capacity", "size", "embedded", "valid", "values", "ma_values_struct"),
        comments=comments if show_comments else {},
        max_width={"comment": 40, "value": 15 + 20 * (1 - int(show_comments))},
    )
    return table


def _getstruct_dict_values_table_str(ma_values: struct_dict.MaValues) -> str:
    table_values_cnt = PrettyTable(field_names=["n"])
    table_values_struct = PrettyTable(
        title=f"{ma_values['_info_type_values']}values",
        field_names=["ptr"],
    )
    table_values_extra = PrettyTable(field_names=["*ptr"])

    ptrs = ma_values["values"]
    values = ma_values["_info_values_values"]
    for idx, (ptr, value) in enumerate(zip(ptrs, values)):
        table_values_cnt.add_row([idx])
        table_values_struct.add_row([utils._hex_address_format(ptr)])
        table_values_extra.add_row([utils._format_value(value)])

    return utils._join_tables(
        table_values_cnt,
        table_values_struct,
        table_values_extra,
        separator="",
        offsets=[2, 0, 2],
    )


# ---------------------------------------------------------------------------
# Публичная точка входа
# ---------------------------------------------------------------------------


class DictFormatter(BaseFormatter[dict[Any, Any]]):
    """Форматтер отчёта для dict-объектов."""

    _target_type = dict

    def _get_report_parts(self) -> list[str]:
        structure = self._structure
        ma_keys = structure["ma_keys"]
        ma_values = structure.get("ma_values")
        show_comments = self._show_comments

        parts = [
            str(_getstruct_dict_object_table(structure, show_comments)),
            str(_getstruct_dict_keys_object_table(structure, ma_keys, show_comments)),
            str(_getstruct_dict_item_struct_table(ma_keys, show_comments)),
            _getstruct_dict_key_indices_table_str(ma_keys),
            _getstruct_dict_key_entries_table_str(ma_keys),
        ]
        if ma_values:
            parts.extend(
                [
                    str(
                        _getstruct_dict_values_object_table(
                            structure, ma_values, show_comments
                        )
                    ),
                    _getstruct_dict_values_table_str(ma_values),
                ]
            )
        return parts
