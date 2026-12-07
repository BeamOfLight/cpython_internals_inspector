[English](../en/supported_types.md) | [Русский](supported_types.md)

# Поддерживаемые типы

## Матрица

| Type              | 3.11 | 3.12 | 3.13 | 3.14 | 3.15 |
|-------------------|:----:|:----:|:----:|:----:|:----:|
| `dict`            |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `set`/`frozenset` |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `list`            |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `tuple`           |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `int`             |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |

✅ — реализовано, 🚧 — запланировано.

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

## См. также

[README](../../README.ru.md) — обзор проекта.
[Репозиторий на GitHub.](https://github.com/BeamOfLight/cpython_internals_inspector)
