"""TypedDict-описания структуры PyDictObject (результат get_dict_structure).

Набор полей зависит от версии CPython:
  3.11–3.12 — ma_values имеет тип PyObject **; поля capacity/size/embedded/valid отсутствуют
  3.13+     — ma_values имеет тип PyDictValues *; поля capacity/size/embedded/valid присутствуют
  3.11+     — dk_entries содержит hash только для GENERAL
"""

from typing import Any, NotRequired, TypedDict

from .struct_common import CommonFields


# ---------------------------------------------------------------------------
# Элементы dk_entries
# ---------------------------------------------------------------------------


class Entry(TypedDict):
    """Одна запись из dk_entries (адреса).

    hash присутствует только для PyDictKeyEntry (GENERAL).
    me_key / me_value — адреса указателей (int) или None, если слот пуст.
    """

    hash: NotRequired[int]  # только для GENERAL
    me_key: int | None
    me_value: int | None


class EntryValue(TypedDict):
    """Одна запись из _info_values_dk_entries (реальные значения)."""

    me_key: Any
    me_value: Any


# ---------------------------------------------------------------------------
# ma_values
# ---------------------------------------------------------------------------


class MaValues(TypedDict):
    """Содержимое PyDictValues (поле ma_values) для split-словарей."""

    # Поля 3.13+. В 3.11–3.12 отсутствуют.
    capacity: NotRequired[int]
    _info_type_capacity: NotRequired[str]  # "uint8_t"
    size: NotRequired[int]
    _info_type_size: NotRequired[str]  # "uint8_t"
    embedded: NotRequired[int]
    _info_type_embedded: NotRequired[str]  # "uint8_t"
    valid: NotRequired[int]
    _info_type_valid: NotRequired[str]  # "uint8_t"

    # Два параллельных списка длины dk_nentries
    values: list[int | None]  # адреса PyObject * или None
    _info_values_values: list[Any]  # реальные значения или None

    # Метаданные массива values[]
    _info_ptr_values: int | None  # адрес values[] (PyObject **)
    _info_type_values: str  # "PyObject *"


# ---------------------------------------------------------------------------
# ma_keys
# ---------------------------------------------------------------------------


class MaKeys(TypedDict):
    """Содержимое PyDictKeysObject (поле ma_keys)."""

    # Скалярные поля dk_* и их типы (SET_FIELD_WITH_TYPE)
    dk_refcnt: int
    _info_type_dk_refcnt: str  # "Py_ssize_t"
    dk_log2_size: int
    _info_type_dk_log2_size: str  # "uint8_t"
    dk_log2_index_bytes: int
    _info_type_dk_log2_index_bytes: str  # "uint8_t"
    dk_kind: int
    _info_type_dk_kind: str  # "uint8_t"
    dk_version: int
    _info_type_dk_version: str  # "uint32_t"
    dk_usable: int
    _info_type_dk_usable: str  # "Py_ssize_t"
    dk_nentries: int
    _info_type_dk_nentries: str  # "Py_ssize_t"

    # Строковое имя режима: "GENERAL" | "UNICODE" | "SPLIT" | "UNKNOWN"
    _info_dk_kind: str

    # dk_indices
    dk_indices: list[int]
    _info_dk_indices: list[str]  # "EMPTY" | "DUMMY" | str(int)
    _info_ptr_dk_indices: int | None
    _info_type_dk_indices: str  # "char[]"
    _info_dk_indices_elem_size: int
    _info_dk_indices_elem_type: str  # "int8_t" | "int16_t" | "int32_t" | "int64_t"

    # dk_entries
    dk_entries: list[Entry | None]
    _info_values_dk_entries: list[EntryValue | None]
    _info_dk_entries_elem_size: int
    _info_dk_entries_elem_type: str  # "PyDictKeyEntry" | "PyDictUnicodeEntry"


# ---------------------------------------------------------------------------
# Корень
# ---------------------------------------------------------------------------


class DictStructure(CommonFields, TypedDict):
    """Результат get_dict_structure()."""

    # Поля PyDictObject
    ma_used: int
    _info_type_ma_used: str  # "Py_ssize_t"
    _info_ptr_ma_keys: int | None
    _info_type_ma_keys: str  # "PyDictKeysObject *"
    _info_ptr_ma_values: int | None
    _info_type_ma_values: str  # "PyDictValues *" (3.13+) | "PyObject **" (3.11–3.12)

    # Вложенные структуры
    ma_keys: MaKeys
    ma_values: MaValues | None  # None для combined-словарей
