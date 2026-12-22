[English](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/README.md) | [Русский](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/README.ru.md)

# CPython Internals Inspector

![Logo](https://raw.githubusercontent.com/BeamOfLight/cpython_internals_inspector/main/assets/cpython-internals-inspector-logo-1280x640.png)

----

[![PyPI Version](https://img.shields.io/pypi/v/cpython_internals_inspector)](https://pypi.org/project/cpython-internals-inspector/)
[![PyPI Python Version](https://img.shields.io/pypi/pyversions/cpython-internals-inspector)](https://pypi.org/project/cpython-internals-inspector/)
[![PyPI Wheel](https://img.shields.io/pypi/wheel/cpython-internals-inspector)](https://pypi.org/project/cpython-internals-inspector/)
[![codecov](https://codecov.io/gh/BeamOfLight/cpython_internals_inspector/branch/main/graph/badge.svg)](https://codecov.io/gh/BeamOfLight/cpython_internals_inspector)
[![License](https://img.shields.io/badge/license-MIT-yellow.svg?style=flat)](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/LICENSE)

Инструмент для просмотра внутреннего устройства объектов CPython:
словарей, множеств, списков, кортежей и целых чисел.

## ⚠️ Ограничения

- Работает **только с CPython 3.11 – 3.15**.
- Использует **внутренние заголовки** (`Include/internal/pycore_dict.h`,
  `pycore_setobject.h` и т.д.), которые не являются стабильным API.
  Сборка привязана к конкретной версии CPython и может сломаться при
  переходе на другую минорную версию.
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

### Словарь

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_dict/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show({1:5}, show_comments=True)
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_dict/0_out_py314.tmpl -->
```
type: dict
ptr: 0x71aa88c9acc0
repr: {1: 5}

+-----------------------------------------------------------------------------------------------+
|                                      PyDictObject *object                                     |
+-----------------+--------------------+------+----------------+--------------------------------+
| field           | type               | size | value          | comment                        |
+-----------------+--------------------+------+----------------+--------------------------------+
| ma_used         | Py_ssize_t         | 8    | 1              | Number of items in the         |
|                 |                    |      |                | dictionary.                    |
| _ma_watcher_tag | uint64_t           | 8    | 0              | Watcher tag (PEP 669, 3.12+).  |
|                 |                    |      |                | Used by the monitoring API to  |
|                 |                    |      |                | detect dictionary mutations.   |
| ma_keys         | PyDictKeysObject * | 8    | 0x71aa887a32d0 | Shared keys/indices/entries    |
|                 |                    |      |                | table.                         |
| ma_values       | PyDictValues *     | 8    | NULL           | Per-instance values for split  |
|                 |                    |      |                | dicts, NULL for combined.      |
+-----------------+--------------------+------+----------------+--------------------------------+
| total           |                    | 32   |                |                                |
+-----------------+--------------------+------+----------------+--------------------------------+

+--------------------------------------------------------------------------------------------+
|                                 PyDictKeysObject *ma_keys                                  |
+----------------------+------------+------+----------------+--------------------------------+
| field                | type       | size | value          | comment                        |
+----------------------+------------+------+----------------+--------------------------------+
| dk_refcnt            | Py_ssize_t | 8    | 1              | How many dicts currently share |
|                      |            |      |                | this keys object.              |
| dk_log2_size         | uint8_t    | 1    | 3              | Logarithmic size of the hash   |
|                      |            |      |                | table (dk_indices).            |
| dk_log2_index_bytes  | uint8_t    | 1    | 3              | Logarithmic size of the hash   |
|                      |            |      |                | table (dk_indices) by bytes.   |
| dk_kind              | uint8_t    | 1    | 0              | Kind of keys: 0 / 1 / 2        |
| dk_version           | uint32_t   | 4    | 0              | Version number. Reset to 0 by  |
|                      |            |      |                | any modification to keys.      |
| dk_usable            | Py_ssize_t | 8    | 4              | Number of usable entries in    |
|                      |            |      |                | dk_entries.                    |
| dk_nentries          | Py_ssize_t | 8    | 1              | Number of used entries in      |
|                      |            |      |                | dk_entries.                    |
| dk_indices           | char[]     | 32   | 0x71aa887a32f0 | Actual hash table of dk_size   |
|                      |            |      |                | entries. It holds indices in   |
|                      |            |      |                | dk_entries, or DKIX_EMPTY(-1)  |
|                      |            |      |                | or DKIX_DUMMY(-2).             |
|                      |            |      |                | PyDictKeyEntry or              |
|                      |            |      |                | PyDictUnicodeEntry             |
|                      |            |      |                | dk_entries[] array follows     |
+----------------------+------------+------+----------------+--------------------------------+
| dk_indices_elem_size |            |      | 1              |                                |
| dk_kind              |            |      | GENERAL        | Kind of keys: 0 / 1 / 2        |
| dk_size              |            |      | 8              |                                |
| dk_index_bytes       |            |      | 8              |                                |
+----------------------+------------+------+----------------+--------------------------------+
| total                |            | 63   |                |                                |
+----------------------+------------+------+----------------+--------------------------------+

+------------------------------------------------------------------------------+
|                                PyDictKeyEntry                                |
+----------+------------+------+-----------------------------------------------+
| field    | type       | size | comment                                       |
+----------+------------+------+-----------------------------------------------+
| me_hash  | Py_hash_t  | 8    | Cached hash of the key (PyDictKeyEntry only). |
| me_key   | PyObject * | 8    | Pointer to the key object.                    |
| me_value | PyObject * | 8    | Pointer to the value object.                  |
+----------+------------+------+-----------------------------------------------+
| total    |            | 24   |                                               |
+----------+------------+------+-----------------------------------------------+

     +------------+
     |  int8_t[]  |
     | dk_indices |
+---++------------+
| n || ix         |
+---++------------+
| 0 || EMPTY      |
| 1 || 0          |
| 2 || EMPTY      |
| 3 || EMPTY      |
| 4 || EMPTY      |
| 5 || EMPTY      |
| 6 || EMPTY      |
| 7 || EMPTY      |
+---++------------+

     +-------------------------------+
     |  PyDictKeyEntry[] dk_entries  |
+---++---------+----------+----------++---------+-----------+
| n || me_hash |  me_key  | me_value || *me_key | *me_value |
+---++---------+----------+----------++---------+-----------+
| 0 ||   0x1   | 0xad7e70 | 0xad7ef0 ||    1    |     5     |
+---++---------+----------+----------++---------+-----------+

```
<!-- docsub: end #code -->

### Множество

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_set/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show(set("abc"), show_comments=True)
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_set/0_out_py314.tmpl -->
```
type: set
ptr: 0x7d42266119a0
repr: {'c', 'b', 'a'}

+---------------------------------------------------------------------------------------------+
|                                     PySetObject *object                                     |
+-------------+------------+------+----------------+------------------------------------------+
| field       | type       | size | value          | comment                                  |
+-------------+------------+------+----------------+------------------------------------------+
| fill        | Py_ssize_t | 8    | 3              | Number of filled slots (active + dummy). |
|             |            |      |                | Resize is triggered when fill > mask/2.  |
| used        | Py_ssize_t | 8    | 3              | Number of active entries (len of the     |
|             |            |      |                | set).                                    |
| mask        | Py_ssize_t | 8    | 0x7            | Mask for table index: idx = hash & mask. |
| hash        | Py_hash_t  | 8    | -0x1           | Cached hash of the frozenset (-1 if not  |
|             |            |      |                | yet computed). For a regular set this    |
|             |            |      |                | field is not used.                       |
| finger      | Py_ssize_t | 8    | 0              | Search finger: starting index for the    |
|             |            |      |                | next lookup.                             |
| table       | setentry * | 8    | 0x7d42266119e0 | Hash table with mask+1 entries. Entries  |
|             |            |      |                | are setentry {key, hash}. key == NULL    |
|             |            |      |                | means empty slot, key == _PySet_Dummy    |
|             |            |      |                | means deleted slot.                      |
| smalltable  | setentry[] | 128  | 0x7d42266119e0 | The table points to a fixed-size         |
|             |            |      |                | smalltable for small tables or to        |
|             |            |      |                | additional malloc'ed memory for bigger   |
|             |            |      |                | tables. The table pointer is never NULL  |
|             |            |      |                | which saves us from repeated runtime     |
|             |            |      |                | null-tests.                              |
| weakreflist | PyObject * | 8    | NULL           | List of weak references to the object    |
|             |            |      |                | (NULL if none). Used by weakref.ref /    |
|             |            |      |                | weakref.WeakSet.                         |
+-------------+------------+------+----------------+------------------------------------------+
| total       |            | 184  |                |                                          |
+-------------+------------+------+----------------+------------------------------------------+

+--------------------------------------------------------+
|                        setentry                        |
+-------+------------+------+----------------------------+
| field | type       | size | comment                    |
+-------+------------+------+----------------------------+
| hash  | Py_hash_t  | 8    | Cached hash of the key.    |
| key   | PyObject * | 8    | Pointer to the key object. |
+-------+------------+------+----------------------------+
| total |            | 16   |                            |
+-------+------------+------+----------------------------+

     +--------------------------------+
     |      setentry *smalltable      |
+---++---------------------+----------++------+
| n || hash                | key      || *key |
+---++---------------------+----------++------+
| 0 || 0x0                 | NULL     ||      |
| 1 || 0x23a8541910aff071  | 0xae8350 ||  c   |
| 2 || 0x0                 | NULL     ||      |
| 3 || -0x418b9d34ba8b9bed | 0xae8320 ||  b   |
| 4 || 0x0                 | NULL     ||      |
| 5 || 0x0                 | NULL     ||      |
| 6 || -0x352ac73e65a7ad0a | 0xae82f0 ||  a   |
| 7 || 0x0                 | NULL     ||      |
+---++---------------------+----------++------+

```
<!-- docsub: end #code -->

### Список

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_list/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show([1, 2, 3], show_comments=True)
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_list/0_out_py314.tmpl -->
```
type: list
ptr: 0x719e2679a140
repr: [1, 2, 3]

+--------------------------------------------------------------------------------------------+
|                                    PyListObject *object                                    |
+-----------+-------------+------+----------------+------------------------------------------+
| field     | type        | size | value          | comment                                  |
+-----------+-------------+------+----------------+------------------------------------------+
| ob_size   | Py_ssize_t  | 8    | 3              | Number of items in the list (len of the  |
|           |             |      |                | list).                                   |
| allocated | Py_ssize_t  | 8    | 4              | Number of slots allocated in ob_item[].  |
|           |             |      |                | ob_size <= allocated. Resize is          |
|           |             |      |                | triggered when ob_size == allocated.     |
| ob_item   | PyObject ** | 8    | 0x719e2709e3b0 | Array of PyObject * pointers with        |
|           |             |      |                | allocated slots. Only the first ob_size  |
|           |             |      |                | slots are in use; the rest are NULL.     |
+-----------+-------------+------+----------------+------------------------------------------+
| total     |             | 24   |                |                                          |
+-----------+-------------+------+----------------+------------------------------------------+

     +--------------------+
     | PyObject **ob_item |
+---++--------------------++------+
| n || ptr                || *ptr |
+---++--------------------++------+
| 0 || 0xad7e70           ||  1   |
| 1 || 0xad7e90           ||  2   |
| 2 || 0xad7eb0           ||  3   |
| 3 || NULL               ||      |
+---++--------------------++------+

```
<!-- docsub: end #code -->

### Целое число

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_int/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show(1, show_comments=True)
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_int/0_out_py314.tmpl -->
```
type: int
ptr: 0xad7e70
repr: 1

+---------------------------------------------------------------------------------------------+
|                                     PyLongObject *object                                    |
+--------------------+-----------+------+----------+------------------------------------------+
| field              | type      | size | value    | comment                                  |
+--------------------+-----------+------+----------+------------------------------------------+
| ob_digit           | digit *   | 8    | 0xad7e88 | Array of digits (base 2**PyLong_SHIFT).  |
|                    |           |      |          | The least significant digit is           |
|                    |           |      |          | ob_digit[0].                             |
| lv_tag             | uintptr_t | 8    | 12       | uintptr_t lv_tag (3.12+ only):           |
+--------------------+-----------+------+----------+------------------------------------------+
| digit_size         |           |      | 4        |                                          |
| ndigits            |           |      | 1        |                                          |
| layout             |           |      | compact  |                                          |
| bits_per_digit     |           |      | 30       |                                          |
| sign               |           |      | 0        |                                          |
| lv_tag_digit_count |           |      | 1        |                                          |
| lv_tag_sign_bits   |           |      | 0        |                                          |
+--------------------+-----------+------+----------+------------------------------------------+
| total              |           | 16   |          |                                          |
+--------------------+-----------+------+----------+------------------------------------------+

     +-----------------+
     | digit *ob_digit |
+---++-----------------+
| n || digit           |
+---++-----------------+
| 0 || 1               |
+---++-----------------+

```
<!-- docsub: end #code -->

### Сравнение

`compare(obj1, obj2)` печатает diff внутренних структур двух объектов
одного типа. Шапка `From:`/`To:` показывает `repr` объектов, а таблица
ниже — что изменилось.

> Поля, начинающиеся с `_info_`, — это **метаданные**, а не реальные
> поля структуры. Они добавляются инспектором для читаемости:
> `_info_ptr_*` — адрес соответствующего поля структуры, `_info_type_*` —
> имя C-типа, `_info_values_*` — параллельный список реальных значений,
> а `_info_repr`, `_info_ptr`, `_info_type`, `_info_type_py` — общие поля,
> добавляемые для каждого объекта. Поля без префикса `_info_` — это
> реальные поля структуры CPython.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_compare/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.compare(("a","b",),(1,))
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_compare/0_out_py314.tmpl -->
```
From: ('a', 'b')
To:   (1,)

Values changed:
  *ob_item[0]                                      a => 1
  _info_ptr                           0x7bb981a21980 => 0x7bb981b1a0c0
  _info_ptr_ob_item                   0x7bb981a219a0 => 0x7bb981b1a0e0
  ob_hash                         0x55cbbc0a32c228b5 => 0xa3cb0227e5be44b1
  ob_item[0]                                0xae82f0 => 0xad7e70
  ob_size                                          2 => 1
Iterable item removed:
  *ob_item[1]                                      b
  ob_item[1]                                0xae8320

```
<!-- docsub: end #code -->

### Трекеры

Трекеры оборачивают контейнер и печатают diff внутренней структуры
после каждой мутации.

> Поля, начинающиеся с `_info_`, — это **метаданные**, а не реальные
> поля структуры. Они добавляются инспектором для читаемости:
> `_info_ptr_*` — адрес соответствующего поля структуры, `_info_type_*` —
> имя C-типа, `_info_values_*` — параллельный список реальных значений,
> а `_info_repr`, `_info_ptr`, `_info_type`, `_info_type_py` — общие поля,
> добавляемые для каждого объекта. Поля без префикса `_info_` — это
> реальные поля структуры CPython.

Для словарей `DictTracker` дополнительно эмулирует алгоритм пробирования
CPython (`perturb >>= PERTURB_SHIFT; i = (5*i + 1 + perturb) & mask`)
для `__getitem__`, `__setitem__` и `__delitem__`. Это показывает, как
CPython шаг за шагом проходит по `dk_indices` при поиске ключа, обрабатывая
`EMPTY`, `DUMMY`, несовпадение хэшей и коллизии ключей.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_tracker/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

s = cii.SetTracker(set("lemon"))
s.add(1)
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_tracker/0_out_py314.tmpl -->
```
From: {'e', 'o', 'n', 'l', 'm'}
To:   {1, 'e', 'o', 'n', 'l', 'm'}

Values changed:
  _info_values_table[1]                             NULL => 1
  fill                                                 5 => 6
  table[1].hash                                      0x0 => 0x1
  table[1].key                                      NULL => 11370096
  used                                                 5 => 6

```
<!-- docsub: end #code -->

Таблица пробирования для мутации словаря показана ниже. Каждая строка —
один шаг пробы: `i` — индекс слота, `ix` — значение в `dk_indices[i]`
(`EMPTY`, `DUMMY` или индекс записи), `perturb` — текущее значение
perturb, а `comment` объясняет пробу и то, как пересчитываются `perturb`
и `i` для следующего шага.

> В diff ниже также есть строки `INFO:` и строки `*ma_keys->...` /
> `_info_values_*`. Это **метаданные**, а не реальные поля структуры:
> `INFO(...)` показывает строковые метки для `dk_indices`
> (`EMPTY`/`DUMMY`), `*field` — разыменованное значение, а `_info_*`-
> поля добавляются инспектором для читаемости.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_tracker_dict_emulate_probing/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

d = cii.DictTracker({1:10})
d["a"] = 20
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_tracker_dict_emulate_probing/0_out_py314.tmpl -->
```
Probing for key 'a'
  hash = -0x10744649a4dc322f
  mask = 0x7 (dk_size = 8)
  initial i = hash & mask = 1
  initial perturb = hash & 0xffffffffffffffff = 0xef8bb9b65b23cdd1
  next_i = (5 * i + 1 + perturb) & mask

+------------------------------------------------------------------------+
|                             Probing steps                              |
+---+---+-----------+----------------------------------------------------+
| n | i | perturb   | comment                                            |
+---+---+-----------+----------------------------------------------------+
| 0 | 1 | 0xef8bb9b | ix = dk_indices[1] = 0                             |
|   |   | 65b23cdd1 | dk_entries[0].hash = 0x1 differs from              |
|   |   |           | -0x10744649a4dc322f                                |
|   |   |           | next_perturb = 0xef8bb9b65b23cdd1 >> 5 =           |
|   |   |           | 0x77c5dcdb2d91e6e                                  |
|   |   |           | next_i = (5*1 + 1 + 0x77c5dcdb2d91e6e) & 0x7 = 4   |
|   |   |           | HASH_DIFFERS => continue probing                   |
+---+---+-----------+----------------------------------------------------+
| 1 | 4 | 0x77c5dcd | ix = dk_indices[4] = -1 (EMPTY)                    |
|   |   | b2d91e6e  | KEY_NOT_FOUND                                      |
+---+---+-----------+----------------------------------------------------+

From: {1: 10}
To:   {1: 10, 'a': 20}

Values changed:
  INFO: ma_keys->dk_indices[4]                              EMPTY => 1
  ma_keys->dk_indices[4]                                       -1 => 1
  ma_keys->dk_nentries                                          1 => 2
  ma_keys->dk_usable                                            4 => 3
  ma_keys._info_tsize_dk_indices                               32 => 56
  ma_used                                                       1 => 2
Iterable item added:
  *ma_keys->dk_entries[1]          {'me_key': 'a', 'me_value': 20}
  ma_keys->dk_entries[1]           {'me_hash': -1185649884017734191, 'me_key': 11436784, 'me_value': 11370704}

```
<!-- docsub: end #code -->

Чтобы запустить пробирование без трекера, используйте `emulate_probing`
из `cpython_internals_inspector.trackers.probing`:

```python
import cpython_internals_inspector as cii
from cpython_internals_inspector.trackers.probing import emulate_probing

d = {1: 10, 2: 20}
structure = cii.get_structure(d)
print(emulate_probing(2, structure))
```

## Документация

- [Индекс](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/index.md)
- [Условные обозначения](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [API](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/api.md)
- [Поддерживаемые типы](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/supported_types.md)

## Лицензия

MIT. См. [LICENSE](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/LICENSE).
