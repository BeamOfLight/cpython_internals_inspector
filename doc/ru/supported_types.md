[English](../en/supported_types.md) | [Русский](supported_types.md)

# Поддерживаемые типы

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
  экземпляров); содержит `capacity`, `size`, `embedded`, `valid` и
  `values`.

Поле `dk_kind` принимает одно из значений `GENERAL`, `UNICODE` или
`SPLIT`.

## `set` и `frozenset`

Для `set` и `frozenset` `get_structure` возвращает `SetStructure` с полями:

- `fill` — число заполненных слотов (активные + dummy).
- `used` — число активных элементов.
- `mask` — маска для индекса таблицы.
- `hash` — кэшированный хэш (только для `frozenset`; `-1`, если не
  вычислен).
- `finger` — «палец» поиска.
- `table` — хеш-таблица на `mask + 1` записей.
- `smalltable` — встроенная маленькая таблица (`PySet_MINSIZE` = 8
  записей).

Каждый `setentry` содержит `idx`, `hash`, `key_ptr` и `key`. У пустых и
удалённых слотов `key == None` и `key_ptr == None`.

## `list`

Для `list` `get_structure` возвращает `ListStructure` с полями:

- `ob_size` — число элементов в списке.
- `allocated` — число выделенных слотов в `ob_item[]` (>= `ob_size`).
- `ob_item` — массив указателей `PyObject *` на `allocated` слотов;
  используются только первые `ob_size`.

Каждый элемент `ob_item` содержит `idx`, `ptr` и `value`.

## `tuple`

Для `tuple` `get_structure` возвращает `TupleStructure` с полями:

- `ob_size` — число элементов в кортеже.
- `ob_item` — массив указателей `PyObject *` на `ob_size` слотов.

В отличие от `list`, у `tuple` нет отдельного поля `allocated`: размер
фиксирован при создании.

## `int`

Для `int` `get_structure` возвращает `IntStructure` с полями:

- `ndigits` — число цифр в `ob_digit[]`.
- `sign` — 0 для положительного, 1 для нуля, 2 для отрицательного.
- `digit_size` — размер одной цифры в байтах (`sizeof(digit)`).
- `bits_per_digit` — число бит на цифру (`PyLong_SHIFT`).
- `ob_digit` — массив цифр (основание `2**bits_per_digit`).
- `layout` — маркер внутреннего layout: `"legacy (ob_size + ob_digit)"`
  для 3.11, `"compact (_PyLongValue with lv_tag)"` для 3.12+.

Набор полей зависит от версии CPython:

- 3.11: `ob_size` (знак и число цифр).
- 3.12+: `lv_tag`, `lv_tag_sign_bits`, `lv_tag_digit_count`.

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also.tmpl -->
## См. также

- [README](../../README.ru.md) — обзор проекта.
- [Репозиторий на GitHub.](https://github.com/BeamOfLight/cpython_internals_inspector)
<!-- docsub: end -->
