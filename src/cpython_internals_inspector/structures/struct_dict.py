"""TypedDict-описания структуры PyDictObject (результат get_dict_structure).

Набор полей зависит от версии CPython:
  3.11–3.12 — ma_values имеет тип PyObject **; поля capacity/size/embedded/valid отсутствуют
  3.13+     — ma_values имеет тип PyDictValues *; поля capacity/size/embedded/valid присутствуют
  3.11+     — dk_entries содержит hash только для GENERAL

Поля, записанные через SET_FIELD_WITH_TYPE, имеют пару:
  _info_type_<field>  — имя C-типа
  _info_tsize_<field> — размер типа в байтах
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

    me_hash: NotRequired[int]  # только для GENERAL
    me_key: int | None
    me_value: int | None


class EntryValue(TypedDict):
    """Одна запись из _info_values__dk_entries (реальные значения)."""

    me_key: Any
    me_value: Any


# ---------------------------------------------------------------------------
# Описание структуры элемента dk_entries[]
# ---------------------------------------------------------------------------


class ItemStructDesc(TypedDict):
    """Описание структуры элемента dk_entries[].

    Плоский словарь: для самой структуры — _info_type / _info_tsize,
    для каждого поля — _info_type_<field> / _info_tsize_<field>.
    """

    _info_type: str  # "PyDictKeyEntry" | "PyDictUnicodeEntry"
    _info_tsize: int  # sizeof(struct): 24/16 (64-bit) | 12/8 (32-bit)

    # PyDictKeyEntry (GENERAL)
    _info_type__me_hash: NotRequired[str]  # "Py_hash_t"
    _info_tsize__me_hash: NotRequired[int]  # sizeof(Py_hash_t): 4 | 8

    # Общие для PyDictKeyEntry и PyDictUnicodeEntry
    _info_type__me_key: str  # "PyObject *"
    _info_tsize__me_key: int  # sizeof(PyObject *): 4 | 8
    _info_type__me_value: str  # "PyObject *"
    _info_tsize__me_value: int  # sizeof(PyObject *): 4 | 8


# ---------------------------------------------------------------------------
# ma_values
# ---------------------------------------------------------------------------


class MaValues(TypedDict):
    """Содержимое PyDictValues (поле ma_values) для split-словарей."""

    # Поля 3.13+. В 3.11–3.12 отсутствуют.
    capacity: NotRequired[int]
    _info_type__capacity: NotRequired[str]  # "uint8_t"
    _info_tsize_capacity: NotRequired[int]  # sizeof(uint8_t) == 1
    size: NotRequired[int]
    _info_type__size: NotRequired[str]  # "uint8_t"
    _info_tsize_size: NotRequired[int]  # sizeof(uint8_t) == 1
    embedded: NotRequired[int]
    _info_type__embedded: NotRequired[str]  # "uint8_t"
    _info_tsize_embedded: NotRequired[int]  # sizeof(uint8_t) == 1
    valid: NotRequired[int]
    _info_type__valid: NotRequired[str]  # "uint8_t"
    _info_tsize_valid: NotRequired[int]  # sizeof(uint8_t) == 1

    # Два параллельных списка длины dk_nentries (+ зарезервированные слоты)
    values: list[int | None]  # адреса PyObject * или None
    _info_values__values: list[Any]  # реальные значения или None

    # Метаданные массива values[]
    _info_ptr__values: int | None  # адрес values[] (PyObject **)
    _info_type__values: str  # "PyObject *"


# ---------------------------------------------------------------------------
# ma_keys
# ---------------------------------------------------------------------------


class MaKeys(TypedDict):
    """Содержимое PyDictKeysObject (поле ma_keys)."""

    # Скалярные поля dk_* и их типы (SET_FIELD_WITH_TYPE)
    dk_refcnt: int
    _info_type__dk_refcnt: str  # "Py_ssize_t"
    _info_tsize__dk_refcnt: int  # sizeof(Py_ssize_t): 4 (32-bit) | 8 (64-bit)

    dk_log2_size: int
    _info_type__dk_log2_size: str  # "uint8_t"
    _info_tsize__dk_log2_size: int  # sizeof(uint8_t) == 1

    dk_log2_index_bytes: int
    _info_type__dk_log2_index_bytes: str  # "uint8_t"
    _info_tsize__dk_log2_index_bytes: int  # sizeof(uint8_t) == 1

    dk_kind: int
    _info_type__dk_kind: str  # "uint8_t"
    _info_tsize__dk_kind: int  # sizeof(uint8_t) == 1

    dk_version: int
    _info_type__dk_version: str  # "uint32_t"
    _info_tsize__dk_version: int  # sizeof(uint32_t) == 4

    dk_usable: int
    _info_type__dk_usable: str  # "Py_ssize_t"
    _info_tsize__dk_usable: int  # sizeof(Py_ssize_t): 4 | 8

    dk_nentries: int
    _info_type__dk_nentries: str  # "Py_ssize_t"
    _info_tsize__dk_nentries: int  # sizeof(Py_ssize_t): 4 | 8

    # Строковое имя режима: "GENERAL" | "UNICODE" | "SPLIT" | "UNKNOWN"
    _info__dk_kind: str

    # dk_indices
    dk_indices: list[int]
    _info__dk_indices: list[str]  # "EMPTY" | "DUMMY" | str(int)
    _info_ptr__dk_indices: int | None
    _info_type__dk_indices: str  # "char[]"
    _info_tsize__dk_indices: int  # полный размер dk_indices[] + dk_entries[]
    _info__dk_indices_elem_size: int
    _info__dk_indices_elem_type: str  # "int8_t" | "int16_t" | "int32_t" | "int64_t"

    # Производные значения
    _info__dk_size: int  # 1 << dk_log2_size
    _info__dk_index_bytes: int  # 1 << dk_log2_index_bytes

    # dk_entries
    dk_entries: list[Entry | None]
    _info_values__dk_entries: list[EntryValue | None]
    _info_item_struct__dk_entries: ItemStructDesc


# ---------------------------------------------------------------------------
# Корень
# ---------------------------------------------------------------------------


class DictStructure(CommonFields, TypedDict):
    """Результат get_dict_structure()."""

    # Поля PyDictObject
    ma_used: int
    _info_type__ma_used: str  # "Py_ssize_t"
    _info_tsize__ma_used: int  # sizeof(Py_ssize_t): 4 | 8

    # Python 3.12+
    _ma_watcher_tag: NotRequired[int]
    _info_type__ma_watcher_tag: NotRequired[str]  # "uint64_t"
    _info_tsize__ma_watcher_tag: NotRequired[int]  # sizeof(uint64_t) == 8

    # Python 3.11–3.12 (removed in 3.13)
    ma_version_tag: NotRequired[int]
    _info_type__ma_version_tag: NotRequired[str]  # "uint64_t"
    _info_tsize__ma_version_tag: NotRequired[int]  # sizeof(uint64_t) == 8

    _info_ptr__ma_keys: int | None
    _info_type__ma_keys: str  # "PyDictKeysObject *"
    _info_tsize__ma_keys: int  # sizeof(PyDictKeysObject *): 4 | 8
    _info_ptr__ma_values: int | None
    _info_type__ma_values: str  # "PyDictValues *" (3.13+) | "PyObject **" (3.11–3.12)
    _info_tsize__ma_values: int  # sizeof(PyDictValues *) | sizeof(PyObject **): 4 | 8

    # Полные размеры структур ma_keys / ma_values (на верхнем уровне)
    _info_bytes__ma_keys: int  # полный размер: header + dk_indices[] + dk_entries[]

    _info_bytes__ma_values: int  # полный размер: header + values[]

    # Вложенные структуры
    ma_keys: MaKeys
    ma_values: MaValues | None  # None для combined-словарей
