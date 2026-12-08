[English](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/README.md) | [Русский](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/README.ru.md)

# cpython_internals_inspector

[![PyPI Version](https://img.shields.io/pypi/v/cpython_internals_inspector)](https://pypi.org/project/cpython-internals-inspector/)
[![PyPI Python Version](https://img.shields.io/pypi/pyversions/cpython-internals-inspector)](https://pypi.org/project/cpython-internals-inspector/)
[![PyPI Wheel](https://img.shields.io/pypi/wheel/cpython-internals-inspector)](https://pypi.org/project/cpython-internals-inspector/)
[![codecov](https://codecov.io/gh/BeamOfLight/cpython_internals_inspector/branch/main/graph/badge.svg)](https://codecov.io/gh/BeamOfLight/cpython_internals_inspector)
[![License](https://img.shields.io/badge/license-MIT-yellow.svg?style=flat)](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/LICENSE)

Инструмент для просмотра внутреннего устройства объектов CPython:
словарей, множеств.

## ⚠️ Ограничения

- Работает **только с CPython 3.11 - 3.15**.
- Использует **внутренние заголовки** (`Include/internal/pycore_dict.h`),
  которые не являются стабильным API. Сборка привязана к конкретной
  версии CPython и может сломаться при переходе на другую минорную версию.
- Не поддерживает free-threaded сборки (`Py_GIL_DISABLED`).

## Поддерживаемые типы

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

## Установка

```bash
pip install cpython_internals_inspector
```

Для сборки из исходников требуется локальная копия исходников CPython
соответствующей версии (для `Include/internal`).

## Использование

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/title_example/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show(set("cat"))
```
<!-- docsub: end #code -->


Вывод:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/title_example/0_out_py314.tmpl -->
```
type: set
ptr: 0x76fc4f770c80
repr: {'c', 't', 'a'}

+-------------------------------------------------------------------------------------------------------------+
|                                             PySetObject *object                                             |
+------------+------------+--------------------+--------------------------------------------------------------+
| type       | field      | value              | comment                                                      |
+------------+------------+--------------------+--------------------------------------------------------------+
| Py_ssize_t | fill       | 3                  | Number of filled slots (active + dummy).                     |
|            |            |                    | Resize is triggered when fill > mask/2.                      |
| Py_ssize_t | used       | 3                  | Number of active entries (len of the set).                   |
| Py_ssize_t | mask       | 0x7                | Mask for table index: idx = hash & mask.                     |
| Py_hash_t  | hash       | 0xffffffffffffffff | Cached hash of the frozenset (-1 if not yet computed).       |
|            |            |                    | For a regular set this field is not used.                    |
| Py_ssize_t | finger     | 0                  | Search finger: starting index for the next lookup.           |
| setentry * | table      | 0x76fc4f770cc0     | Hash table with mask+1 entries. Entries are setentry         |
|            |            |                    | {key, hash}. key == NULL means empty slot,                   |
|            |            |                    | key == _PySet_Dummy means deleted slot.                      |
| setentry[] | smalltable | 0x76fc4f770cc0     | The table points to a fixed-size smalltable for small tables |
|            |            |                    | or to additional malloc'ed memory for bigger tables.         |
|            |            |                    | The table pointer is never NULL which saves us from repeated |
|            |            |                    | runtime null-tests.                                          |
+------------+------------+--------------------+--------------------------------------------------------------+

+-------------------------------------------------+
|               setentry *smalltable              |
+---+--------------------+----------+-------------+
| n | hash               | key_ptr  | comment_key |
+---+--------------------+----------+-------------+
| 0 | 0x307a27e2e3c2bcc0 | 0xae8350 | c           |
| 1 | 0x0                | NULL     |             |
| 2 | 0x0                | NULL     |             |
| 3 | 0x0                | NULL     |             |
| 4 | 0x0                | NULL     |             |
| 5 | 0x0                | NULL     |             |
| 6 | 0x70469dacb59842de | 0xae8680 | t           |
| 7 | 0x87d6556669659977 | 0xae82f0 | a           |
+---+--------------------+----------+-------------+

```
<!-- docsub: end #code -->

## Документация

- [API](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/api.md)
- [Поддерживаемые типы](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/supported_types.md)
- [Больше примеров](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/examples/index.md)
- [Локальная сборка wheel-файлов](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/building_wheels.md).

## Разработка

```bash
uv sync --group dev
pre-commit install
pytest
```

## Лицензия

MIT. См. [LICENSE](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/LICENSE).
