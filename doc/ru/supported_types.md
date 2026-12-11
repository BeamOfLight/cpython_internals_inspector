# Поддерживаемые типы

[English](../en/supported_types.md) | [Русский](supported_types.md)

## Матрица

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/supported_types_header.tmpl -->
<!-- docsub: include templates/static/common/supported_types_matrix.tmpl -->
<!-- docsub: include templates/static/ru/supported_types_footer.tmpl -->
| Тип               | 3.11 | 3.12 | 3.13 | 3.14 | 3.15 |
|-------------------|:----:|:----:|:----:|:----:|:----:|
| `dict`            |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `set`/`frozenset` |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `list`            |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `tuple`           |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `int`             |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |

✅ — реализовано, 🚧 — запланировано.
<!-- docsub: end -->

## Ограничения

- Работает только с CPython 3.11 – 3.15.
- Использует внутренние заголовки (`Include/internal/pycore_dict.h`,
  `pycore_setobject.h` и т.д.), которые не являются стабильным API.
  Сборка привязана к конкретной версии CPython и может сломаться при
  переходе на другую минорную версию.
- Не поддерживает free-threaded сборки (`Py_GIL_DISABLED`).

## `dict`

Для `dict` `get_structure` возвращает `DictStructure` с полями:

- `ma_used` — число элементов.
- `ma_keys` — поля `PyDictKeysObject`: `dk_refcnt`, `dk_log2_size`,
  `dk_log2_index_bytes`, `dk_kind`, `dk_version`, `dk_usable`,
  `dk_nentries`, `dk_indices` (хеш-таблица), `dk_entries` (массив записей).
- `ma_values` — присутствует только для split-словарей (`__dict__`
  экземпляров); содержит `capacity`, `size`, `embedded`, `valid`
  (3.13+) и `values` (параллельные списки `values` и
  `_info_values_values`).

Внутри `ma_keys` метаданные:

- `_info_dk_kind` — строковое имя `dk_kind`: `"GENERAL"`, `"UNICODE"`
  или `"SPLIT"`.
- `_info_dk_indices` — параллельный список строковых меток (`"EMPTY"`,
  `"DUMMY"` или `str(index)`) для `dk_indices`.
- `_info_ptr_dk_indices`, `_info_type_dk_indices` — адрес и C-тип
  `dk_indices`.
- `_info_dk_indices_elem_size`, `_info_dk_indices_elem_type` — размер и
  имя типа одного элемента `dk_indices`.
- `_info_values_dk_entries` — параллельный список реальных ключей и
  значений для `dk_entries` (каждый элемент — `{me_key, me_value}` или
  `None`).
- `_info_dk_entries_elem_size`, `_info_dk_entries_elem_type` — размер и
  имя типа одной записи `dk_entries`.

О различии между реальными полями и метаданными `_info_*` см.
[Условные обозначения](legend.md).

## `set` и `frozenset`

Для `set` и `frozenset` `get_structure` возвращает `SetStructure` с
полями:

- `fill` — число заполненных слотов (активные + dummy).
- `used` — число активных элементов.
- `mask` — маска для индекса таблицы.
- `hash` — кэшированный хэш (только для `frozenset`; `-1`, если не
  вычислен).
- `finger` — «палец» поиска.
- `table` — хеш-таблица на `mask + 1` записей; каждый элемент —
  `{hash, key}`.
- `_info_values_table` — параллельный список адресов ключей для `table`
  (`PyLong` или `None`).
- `smalltable` — встроенная маленькая таблица (`PySet_MINSIZE` = 8
  записей); каждый элемент — `{hash, key}`.
- `_info_values_smalltable` — параллельный список адресов ключей для
  `smalltable`.
- `weakreflist` — плоский список адресов weakref-объектов, привязанных
  к множеству (`[]`, если их нет).

У пустых и удалённых слотов `key == None` в `table`/`smalltable` и
`None` в `_info_values_table`/`_info_values_smalltable`.

## `list`

Для `list` `get_structure` возвращает `ListStructure` с полями:

- `ob_size` — число элементов в списке.
- `allocated` — число выделенных слотов в `ob_item[]` (>= `ob_size`).
- `ob_item` — массив адресов `PyObject *` на `allocated` слотов;
  используются только первые `ob_size`.
- `_info_values_ob_item` — параллельный список реальных значений для
  `ob_item` (той же длины); `None` для слотов за пределами `ob_size`.

Оба списка, `ob_item` и `_info_values_ob_item`, имеют длину `allocated`.
Слоты в `[ob_size, allocated)` — `None` в обоих списках.

## `tuple`

Для `tuple` `get_structure` возвращает `TupleStructure` с полями:

- `ob_size` — число элементов в кортеже.
- `ob_item` — массив адресов `PyObject *` на `ob_size` слотов.
- `_info_values_ob_item` — параллельный список реальных значений для
  `ob_item`.
- `ob_hash` — кэшированный хэш кортежа (3.14+; `-1`, если не вычислен).

В отличие от `list`, у `tuple` нет отдельного поля `allocated`: размер
фиксирован при создании, поэтому `ob_item` и `_info_values_ob_item`
имеют длину `ob_size`.

## `int`

Для `int` `get_structure` возвращает `IntStructure` с полями:

- `_info_ndigits` — число цифр в `ob_digit[]`.
- `_info_sign` — 0 для положительного, 1 для нуля, 2 для отрицательного.
- `_info_digit_size` — размер одной цифры в байтах (`sizeof(digit)`).
- `_info_bits_per_digit` — число бит на цифру (`PyLong_SHIFT`).
- `ob_digit` — список цифр (основание `2**_info_bits_per_digit`).
- `_info_layout` — маркер внутреннего layout:
  `"legacy (ob_size + ob_digit)"` для 3.11,
  `"compact (_PyLongValue with lv_tag)"` для 3.12+.

Набор полей зависит от версии CPython:

- 3.11: `ob_size` (знак и число цифр).
- 3.12+: `lv_tag`, `_info_lv_tag_sign_bits`, `_info_lv_tag_digit_count`.

О различии между реальными полями и метаданными `_info_*` см.
[Условные обозначения](legend.md).

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also.tmpl -->
## См. также

- [Индекс](index.md) — оглавление документации.
- [Условные обозначения](legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
