"""Форматирование данных, полученных из get_dict_structure()."""

from __future__ import annotations

from typing import Any, Final, TypedDict

from prettytable import PrettyTable


MAX_TABLE_VALUE_LEN: Final = 20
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
# Типы структуры, возвращаемой get_dict_structure()
# ---------------------------------------------------------------------------

class Entry(TypedDict, total=False):
    hash: int
    me_key: Any
    me_value: Any


class MaKeys(TypedDict):
    dk_refcnt: int
    dk_refcnt_type: str
    dk_kind: int
    dk_kind_type: str
    dk_usable: int
    dk_usable_type: str
    dk_nentries: int
    dk_nentries_type: str
    dk_log2_size: int
    dk_log2_size_type: str
    dk_log2_index_bytes: int
    dk_log2_index_bytes_type: str
    dk_indices: list[int]
    dk_indices_ptr: int
    dk_indices_type: str
    dk_indices_elem_type: str
    dk_entries: list[Entry | None]
    dk_entries_elem_type: str


class Extra(TypedDict):
    entry_size: int
    idx_elem_size: int


class DictStructure(TypedDict):
    """Результат get_dict_structure().

    Поля верхнего уровня соответствуют полям PyDictObject,
    плюс служебный 'repr' и вложенный 'extra'.
    """
    # PyDictObject
    type: str
    ma_used: int
    ma_used_type: str          # "Py_ssize_t"
    ma_keys_ptr: int | None    # адрес или None, если ma_keys == NULL
    ma_keys_type: str          # "PyDictKeysObject *"
    ma_values_ptr: int | None  # адрес или None, если ma_values == NULL
    ma_values_type: str        # "PyDictValues *" (3.13+) или "PyObject **" (3.11–3.12)

    # Вложенные структуры
    ma_keys: MaKeys
    ma_values: list[Any] | None
    extra: Extra

    # Служебное
    repr: str


# ---------------------------------------------------------------------------
# Вспомогательные функции
# ---------------------------------------------------------------------------

def _cut_long_str(text: str, max_length: int = MAX_TABLE_VALUE_LEN) -> str:
    if len(text) > max_length:
        return text[: max_length - 3] + "..."
    return text


def _format_value(value: Any) -> str:
    """Вернуть repr(value), кроме str — для строк выводим содержимое без кавычек."""
    if value is None:
        return "NULL"
    if isinstance(value, str):
        return value
    return repr(value)


def _hex_format(number: int) -> str:
    if number is None:
        return "NULL"
    return f"0x{number & 0xFFFFFFFFFFFFFFFF:x}"


def _ptr_format(ptr: int) -> str:
    if ptr is None:
        return "NULL"
    if isinstance(ptr, int):
        return _hex_format(ptr)
    return repr(ptr)


def _kind_to_str(kind: int) -> str:
    return KIND_NAMES.get(kind, "UNKNOWN")


def create_base_structure_table(
        title: str,
        src: dict,
        fields: list[str],
        comments: dict[str,str]) -> PrettyTable:
    table = PrettyTable(
        title=title,
        align="l",
        field_names=("type", "field", "value", "comment")
    )
    for field in fields:
        value = _ptr_format(src[f"{field}_ptr"]) if f'{field}_ptr' in src else src[field]
        table.add_row((src[f"{field}_type"], field, value, comments.get(field, "")))
    return table

# ---------------------------------------------------------------------------
# Секции вывода
# ---------------------------------------------------------------------------

def _show_dict_object(structure: DictStructure) -> str:
    table = create_base_structure_table(
        title=f"{structure['type']}object",
        src=structure,
        fields=("ma_used", "ma_keys", "ma_values"),
        comments={"ma_used": "Number of items in the dictionary"}
    )
    return f"{table}\n\n"


def _show_dict_keys_object(structure: DictStructure, keys: MaKeys) -> str:
    kind = _kind_to_str(keys["dk_kind"])
    dk_size = 1 << keys["dk_log2_size"]

    dk_size_in_bytes = 1 << keys["dk_log2_index_bytes"]

    table = create_base_structure_table(
        title=f"{structure['ma_keys_type']}ma_keys",
        src=keys,
        fields=(
            "dk_refcnt", "dk_log2_size", "dk_log2_index_bytes",
            "dk_kind", "dk_version", "dk_usable", "dk_nentries",
            "dk_indices"
        ),
        comments={
            "dk_refcnt": "How many dicts currently share this keys object.",
            "dk_log2_size": (
                "Logarithmic size of the hash table (dk_indices)."
                f" Size = {dk_size}"
            ),
            "dk_log2_index_bytes": (
                "Logarithmic size of the hash table (dk_indices) by bytes."
                f" Size = {dk_size_in_bytes}"
            ),
            "dk_kind": f"Kind of keys: {kind}",
            "dk_version": "Version number. Reset to 0 by any modification to keys.",
            "dk_usable": "Number of usable entries in dk_entries.",
            "dk_nentries": "Number of used entries in dk_entries.",
            "dk_indices": "\n".join([
                "Actual hash table of dk_size entries. It holds indices",
                "in dk_entries, or DKIX_EMPTY(-1) or DKIX_DUMMY(-2)",
                "PyDictKeyEntry or PyDictUnicodeEntry dk_entries[] array follows"
            ]),
        }
    )
    return f"{table}\n\n"


def _format_index_slot(val: int) -> str:
    if val == DKIX_EMPTY:
        return "EMPTY"
    if val == DKIX_DUMMY:
        return "DUMMY"
    return val


def _show_dict_key_indices(keys: MaKeys) -> str:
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
        headers += [f"i_{c}", f"slot_{c}"]
    table.field_names = headers
    table.align = "l"

    for row_idx in range(rows_per_column):
        row: list[str] = []
        for col_idx in range(columns_cnt):
            idx = col_idx * rows_per_column + row_idx
            if idx < dk_size:
                row += [str(idx), _format_index_slot(indices[idx])]
            else:
                row += ["", ""]
        table.add_row(row)

    return f"{table}\n\n"


def _entries_field_names(dk_entries_elem_type: str) -> list[str]:
    fields = ["i", "me_key", "me_value", "comment_key", "comment_value"]
    if dk_entries_elem_type == DK_ENTRIES_ELEM_TYPE_KEY:
        fields.insert(1, "hash")
    elif dk_entries_elem_type == DK_ENTRIES_ELEM_TYPE_UNICODE:
        fields.append("comment_hash")
    else:
        raise RuntimeError(f"Unknown dk_entries_elem_type: {dk_entries_elem_type}")
    return fields    


def _entry_row(i: int, entry: Entry, dk_entries_elem_type: str) -> list[Any]:
    me_key = _hex_format(entry.get("me_key"))
    me_value = _hex_format(entry.get("me_value"))
    comment_key = _cut_long_str(_format_value(entry.get("key")))
    comment_value = _cut_long_str(_format_value(entry.get("value")))

    if dk_entries_elem_type == DK_ENTRIES_ELEM_TYPE_KEY:
        return [
            i, _hex_format(entry["hash"]), me_key,
            me_value, comment_key, comment_value]

    if dk_entries_elem_type == DK_ENTRIES_ELEM_TYPE_UNICODE:
        comment_hash = _hex_format(hash(me_key))
        return [
            i, me_key, me_value, comment_key,
            comment_value, comment_hash]

    raise RuntimeError(f"Unknown dk_entries_elem_type: {dk_entries_elem_type}")


def _show_dict_key_entries(keys: MaKeys) -> str:
    dk_entries_elem_type = keys["dk_entries_elem_type"]
    table = PrettyTable(
        title=f"{dk_entries_elem_type}[] dk_entries",
        field_names=_entries_field_names(dk_entries_elem_type)
    )

    empty_row_len = len(table.field_names) - 1
    for i, entry in enumerate(keys["dk_entries"]):
        if entry is None:
            table.add_row([i] + [""] * empty_row_len)
        else:
            table.add_row(_entry_row(i, entry, dk_entries_elem_type))

    return f"{table}\n\n"


def _show_dict_values(ma_values: list[Any] | None, nentries: int) -> str:
    if ma_values is None:
        return "ma_values: NULL\n\n"

    table = PrettyTable(field_names=("i", "me_value"))
    for i in range(nentries):
        table.add_row((i, _format_value(ma_values[i])))
    return f"ma_values:\n{table}\n\n"


def _show_dict_stat(keys: MaKeys, extra: Extra) -> str:
    idx_elem_size = extra["idx_elem_size"]
    dk_entries_elem_type = keys["dk_entries_elem_type"]
    entry_size = extra["entry_size"]

    dk_size = 1 << keys["dk_log2_size"]
    indices_size = 1 << keys["dk_log2_index_bytes"]
    nentries = keys["dk_nentries"]
    entries_size = nentries * entry_size
    total_size = indices_size + entries_size

    return (
        f"indices_elem_size = {idx_elem_size}\n"
        f"indices_count = {dk_size}\n"
        f"indices_size = {indices_size}\n"
        f"dk_entries_elem_type = {dk_entries_elem_type}\n"
        f"entry_size = {entry_size}\n"
        f"entries_count = {nentries}\n"
        f"entries_size = {entries_size}\n"
        f"total_size = {total_size}\n"
    )


# ---------------------------------------------------------------------------
# Публичная точка входа
# ---------------------------------------------------------------------------

def inspect_dict(structure: DictStructure) -> str:
    """Сформировать человекочитаемый отчёт из словаря get_dict_structure()."""
    keys = structure["ma_keys"]
    extra = structure["extra"]
    ma_values = structure.get("ma_values")

    parts = [
        f"cpython_internals_inspector(dict): {structure.get('repr', '<dict>')}\n",
        _show_dict_object(structure),
        _show_dict_keys_object(structure, keys),
        _show_dict_key_indices(keys),
        _show_dict_key_entries(keys),
        _show_dict_values(ma_values, keys["dk_nentries"]),
        _show_dict_stat(keys, extra),
    ]
    return "".join(parts)
