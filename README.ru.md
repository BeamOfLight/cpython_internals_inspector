[English](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/README.md) | [Русский](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/README.ru.md)

# cpython_internals_inspector

[![PyPI Version](https://img.shields.io/pypi/v/cpython_internals_inspector)](https://pypi.org/project/cpython-internals-inspector/)
[![PyPI Python Version](https://img.shields.io/pypi/pyversions/cpython-internals-inspector)](https://pypi.org/project/cpython-internals-inspector/)
[![PyPI Wheel](https://img.shields.io/pypi/wheel/cpython-internals-inspector)](https://pypi.org/project/cpython-internals-inspector/)
[![codecov](https://codecov.io/gh/BeamOfLight/cpython_internals_inspector/branch/main/graph/badge.svg)](https://codecov.io/gh/BeamOfLight/cpython_internals_inspector)
[![License](https://img.shields.io/badge/license-MIT-yellow.svg?style=flat)](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/LICENSE)

Инструмент для просмотра внутреннего устройства объектов CPython:
словарей, их хеш-таблиц, массивов записей и режимов хранения
(split / unicode / general).

## ⚠️ Ограничения

- Работает **только с CPython 3.11 - 3.15**.
- Использует **внутренние заголовки** (`Include/internal/pycore_dict.h`),
  которые не являются стабильным API. Сборка привязана к конкретной
  версии CPython и может сломаться при переходе на другую минорную версию.
- Не поддерживает free-threaded сборки (`Py_GIL_DISABLED`).

## Поддерживаемые типы

| Тип               | 3.11 | 3.12 | 3.13 | 3.14 | 3.15 |
|-------------------|:----:|:----:|:----:|:----:|:----:|
| `dict`            |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `set`/`frozenset` |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `list`            |  🚧  |  🚧  |  🚧  |  🚧  |  🚧  |
| `tuple`           |  🚧  |  🚧  |  🚧  |  🚧  |  🚧  |
| `int`             |  🚧  |  🚧  |  🚧  |  🚧  |  🚧  |

✅ — реализовано, 🚧 — запланировано.

## Установка

```bash
pip install cpython_internals_inspector
```

Для сборки из исходников требуется локальная копия исходников CPython
соответствующей версии (для `Include/internal`).

## Использование

```python
import cpython_internals_inspector as cii

d = {'timmy': 'red', 'test': 'orange', 'barry': 'green', 'guido': 'blue'}
del d['test']
print(cii.inspect(d))
```

Вывод:

```
cpython_internals_inspector(<class 'dict'>): {'timmy': 'red', 'barry': 'green', 'guido': 'blue'}

+-----------------------------------------------------------------------------------------------------------+
|                                            PyDictObject *object                                           |
+--------------------+-----------+----------------+---------------------------------------------------------+
| type               | field     | value          | comment                                                 |
+--------------------+-----------+----------------+---------------------------------------------------------+
| Py_ssize_t         | ma_used   | 3              | Number of items in the dictionary.                      |
| PyDictKeysObject * | ma_keys   | 0x7007991c3e30 | Shared keys/indices/entries table.                      |
| PyDictValues *     | ma_values | NULL           | Per-instance values for split dicts, NULL for combined. |
+--------------------+-----------+----------------+---------------------------------------------------------+

+------------------------------------------------------------------------------------------------------------------------+
|                                               PyDictKeysObject *ma_keys                                                |
+------------+---------------------+----------------+--------------------------------------------------------------------+
| type       | field               | value          | comment                                                            |
+------------+---------------------+----------------+--------------------------------------------------------------------+
| Py_ssize_t | dk_refcnt           | 1              | How many dicts currently share this keys object.                   |
| uint8_t    | dk_log2_size        | 3              | Logarithmic size of the hash table (dk_indices). Size = 8          |
| uint8_t    | dk_log2_index_bytes | 3              | Logarithmic size of the hash table (dk_indices) by bytes. Size = 8 |
| uint8_t    | dk_kind             | 1              | Kind of keys: UNICODE                                              |
| uint32_t   | dk_version          | 0              | Version number. Reset to 0 by any modification to keys.            |
| Py_ssize_t | dk_usable           | 1              | Number of usable entries in dk_entries.                            |
| Py_ssize_t | dk_nentries         | 4              | Number of used entries in dk_entries.                              |
| char[]     | dk_indices          | 0x7007991c3e50 | Actual hash table of dk_size entries. It holds indices             |
|            |                     |                | in dk_entries, or DKIX_EMPTY(-1) or DKIX_DUMMY(-2)                 |
|            |                     |                | PyDictKeyEntry or PyDictUnicodeEntry dk_entries[] array follows    |
+------------+---------------------+----------------+--------------------------------------------------------------------+

+---------------------+
| int8_t[] dk_indices |
+-------+-------------+
| n_0   | slot_0      |
+-------+-------------+
| 0     | DUMMY       |
| 1     | EMPTY       |
| 2     | EMPTY       |
| 3     | EMPTY       |
| 4     | 3           |
| 5     | 0           |
| 6     | EMPTY       |
| 7     | 2           |
+-------+-------------+

+----------------------------------------------------------------------------------------+
|                            PyDictUnicodeEntry[] dk_entries                             |
+---+----------------+----------------+-------------+---------------+--------------------+
| n |     me_key     |    me_value    | comment_key | comment_value |    comment_hash    |
+---+----------------+----------------+-------------+---------------+--------------------+
| 0 | 0x7007991e3120 | 0x7007991e30c0 |    timmy    |      red      | 0xdf970f2ff963f46d |
| 1 |                |                |             |               |                    |
| 2 | 0x7007991e2fa0 | 0x7007991e2f40 |    barry    |     green     | 0x3eb53056a97f35df |
| 3 | 0x7007991e2ee0 | 0x7007991e2e80 |    guido    |      blue     | 0x97fbe940913f02c0 |
+---+----------------+----------------+-------------+---------------+--------------------+
```

## API

- `inspect(obj)` — человекочитаемый отчёт.
- `get_dict_structure(obj)` — словарь с данными о структуре.
- `show(obj)` - print(inspect(obj))

## Разработка

```bash
uv sync --group dev
pre-commit install
pytest
```

## Локальная сборка wheel-файлов

См. [docs/ru/building_wheels.md](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/building_wheels.md).

## Лицензия

MIT. См. [LICENSE](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/LICENSE).