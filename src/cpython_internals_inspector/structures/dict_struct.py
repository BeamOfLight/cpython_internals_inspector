from typing import Any, TypedDict


from typing import Any, NotRequired, TypedDict


class Entry(TypedDict):
    """Одна запись из dk_entries.

    me_key / me_value — адреса указателей (int) или None,
    если слот пуст. key / value — реальные значения (или None).
    Для PyDictKeyEntry (GENERAL) дополнительно есть hash.
    """
    key: Any
    me_key: int | None
    me_value: int | None
    value: Any
    hash: NotRequired[int]          # только для GENERAL


class ValueSlot(TypedDict):
    """Один слот из ma_values.values."""
    ptr: int | None                 # адрес PyObject * или None
    value: Any                      # реальное значение или None


class MaValues(TypedDict):
    """Содержимое PyDictValues (поле ma_values)."""
    capacity: NotRequired[int]
    capacity_type: NotRequired[str]   # "uint8_t"
    size: NotRequired[int]
    size_type: NotRequired[str]       # "uint8_t"
    embedded: NotRequired[int]
    embedded_type: NotRequired[str]   # "uint8_t"
    valid: NotRequired[int]
    valid_type: NotRequired[str]      # "uint8_t"
    values: list[ValueSlot]
    values_ptr: int                   # адрес массива values[]
    values_type: str                  # "PyObject *"


class MaKeys(TypedDict):
    """Содержимое PyDictKeysObject (поле ma_keys)."""
    dk_refcnt: int
    dk_refcnt_type: str             # "Py_ssize_t"
    dk_log2_size: int
    dk_log2_size_type: str          # "uint8_t"
    dk_log2_index_bytes: int
    dk_log2_index_bytes_type: str   # "uint8_t"
    dk_kind: int
    dk_kind_type: str               # "uint8_t"
    dk_version: int
    dk_version_type: str            # "uint32_t"
    dk_usable: int
    dk_usable_type: str             # "Py_ssize_t"
    dk_nentries: int
    dk_nentries_type: str           # "Py_ssize_t"
    dk_indices: list[int]
    dk_indices_ptr: int             # адрес dk_indices (char[])
    dk_indices_type: str            # "char[]"
    dk_indices_elem_size: int
    dk_indices_elem_type: str       # "int8_t" | "int16_t" | "int32_t" | "int64_t"
    dk_entries: list[Entry]
    dk_entries_elem_size: int
    dk_entries_elem_type: str       # "PyDictKeyEntry" | "PyDictUnicodeEntry"


class DictStructure(TypedDict):
    """Результат get_dict_structure()."""
    type: str                       # "PyDictObject *"
    ma_used: int
    ma_used_type: str               # "Py_ssize_t"
    ma_keys_ptr: int | None
    ma_keys_type: str               # "PyDictKeysObject *"
    ma_values_ptr: int | None
    ma_values_type: str             # "PyDictValues *" (3.13+) | "PyObject **" (3.11–3.12)
    ma_keys: MaKeys
    ma_values: NotRequired[MaValues | None]   # отсутствует для combined
