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

cii.show({1:5})
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_dict/0_out_py314.tmpl -->
```
type: dict
ptr: 0x7a34a599ec80
repr: {1: 5}
sys.getsizeof: 224

+---------------------------------------------------------------+
|                      PyDictObject *object                     |
+------------------+--------------------+------+----------------+
| field            | type               | size | value          |
+------------------+--------------------+------+----------------+
| ob_refcnt        | Py_ssize_t         | 8    | 5              |
| ob_type          | PyTypeObject *     | 8    | 0xa8eda0       |
| gc_head          | PyGC_Head          | 16   | PyGC_Head      |
| ma_used          | Py_ssize_t         | 8    | 1              |
| _ma_watcher_tag  | uint64_t           | 8    | 0              |
| ma_keys          | PyDictKeysObject * | 8    | 0x7a34a54a7410 |
| ma_values        | PyDictValues *     | 8    | NULL           |
+------------------+--------------------+------+----------------+
| ma_keys_struct   |                    | 160  |                |
| ma_values_struct |                    | 0    |                |
| base_struct_size |                    | 64   |                |
+------------------+--------------------+------+----------------+
| total_size       |                    | 224  |                |
+------------------+--------------------+------+----------------+

+-----------------------------------------------------------+
|                 PyDictKeysObject *ma_keys                 |
+----------------------+------------+------+----------------+
| field                | type       | size | value          |
+----------------------+------------+------+----------------+
| dk_refcnt            | Py_ssize_t | 8    | 1              |
| dk_log2_size         | uint8_t    | 1    | 3              |
| dk_log2_index_bytes  | uint8_t    | 1    | 3              |
| dk_kind              | uint8_t    | 1    | 0              |
| dk_version           | uint32_t   | 4    | 0              |
| dk_usable            | Py_ssize_t | 8    | 4              |
| dk_nentries          | Py_ssize_t | 8    | 1              |
| dk_indices           | char[]     | 128  | 0x7a34a54a7430 |
+----------------------+------------+------+----------------+
| dk_indices_elem_size |            |      | 1              |
| dk_kind              |            | 1    | GENERAL        |
| dk_size              |            |      | 8              |
| dk_index_bytes       |            |      | 8              |
+----------------------+------------+------+----------------+
| alignment            |            | 1    |                |
| total_size           |            | 160  |                |
+----------------------+------------+------+----------------+

+--------------------------------+
|         PyDictKeyEntry         |
+------------+------------+------+
| field      | type       | size |
+------------+------------+------+
| me_hash    | Py_hash_t  | 8    |
| me_key     | PyObject * | 8    |
| me_value   | PyObject * | 8    |
+------------+------------+------+
| total_size |            | 24   |
+------------+------------+------+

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
| 1 ||         |          |          ||         |           |
| 2 ||         |          |          ||         |           |
| 3 ||         |          |          ||         |           |
| 4 ||         |          |          ||         |           |
+---++---------+----------+----------++---------+-----------+

```
<!-- docsub: end #code -->

### Множество

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_set/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show(set("abc"))
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_set/0_out_py314.tmpl -->
```
type: set
ptr: 0x735780d0d9a0
repr: {'b', 'c', 'a'}
sys.getsizeof: 216

+------------------------------------------------------+
|                 PySetObject *object                  |
+-------------+----------------+------+----------------+
| field       | type           | size | value          |
+-------------+----------------+------+----------------+
| ob_refcnt   | Py_ssize_t     | 8    | 5              |
| ob_type     | PyTypeObject * | 8    | 0xa8b480       |
| gc_head     | PyGC_Head      | 16   | PyGC_Head      |
| fill        | Py_ssize_t     | 8    | 3              |
| used        | Py_ssize_t     | 8    | 3              |
| mask        | Py_ssize_t     | 8    | 0x7            |
| hash        | Py_hash_t      | 8    | -0x1           |
| finger      | Py_ssize_t     | 8    | 0              |
| table       | setentry *     | 8    | 0x735780d0d9e0 |
| smalltable  | setentry[]     | 128  | 0x735780d0d9e0 |
| weakreflist | PyObject *     | 8    | NULL           |
+-------------+----------------+------+----------------+
| table_table |                | 0    |                |
+-------------+----------------+------+----------------+
| total_size  |                | 216  |                |
+-------------+----------------+------+----------------+

+--------------------------------+
|            setentry            |
+------------+------------+------+
| field      | type       | size |
+------------+------------+------+
| hash       | Py_hash_t  | 8    |
| key        | PyObject * | 8    |
+------------+------------+------+
| total_size |            | 16   |
+------------+------------+------+

     +--------------------------------+
     |      setentry *smalltable      |
+---++---------------------+----------++------+
| n || hash                | key      || *key |
+---++---------------------+----------++------+
| 0 || 0x0                 | NULL     ||      |
| 1 || 0x0                 | NULL     ||      |
| 2 || 0xf5ab6107f294d12   | 0xae8320 ||  b   |
| 3 || 0x0                 | NULL     ||      |
| 4 || 0x0                 | NULL     ||      |
| 5 || -0x52ffb7157eff4733 | 0xae8350 ||  c   |
| 6 || -0x383f81005fcf07aa | 0xae82f0 ||  a   |
| 7 || 0x0                 | NULL     ||      |
+---++---------------------+----------++------+

```
<!-- docsub: end #code -->

### Список

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_list/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show([1, 2, 3])
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_list/0_out_py314.tmpl -->
```
type: list
ptr: 0x740196b9a140
repr: [1, 2, 3]
sys.getsizeof: 88

+-----------------------------------------------------------+
|                    PyListObject *object                   |
+------------------+----------------+------+----------------+
| field            | type           | size | value          |
+------------------+----------------+------+----------------+
| ob_refcnt        | Py_ssize_t     | 8    | 5              |
| ob_type          | PyTypeObject * | 8    | 0xa8ffc0       |
| gc_head          | PyGC_Head      | 16   | PyGC_Head      |
| ob_size          | Py_ssize_t     | 8    | 3              |
| allocated        | Py_ssize_t     | 8    | 4              |
| ob_item          | PyObject **    | 8    | 0x74019752e3b0 |
+------------------+----------------+------+----------------+
| ob_item_table    |                | 32   |                |
| base_struct_size |                | 56   |                |
+------------------+----------------+------+----------------+
| total_size       |                | 88   |                |
+------------------+----------------+------+----------------+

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

cii.show(1)
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/readme_int/0_out_py314.tmpl -->
```
type: int
ptr: 0xad7e70
repr: 1
sys.getsizeof: 28

+---------------------------------------------------------+
|                   PyLongObject *object                  |
+--------------------+----------------+------+------------+
| field              | type           | size | value      |
+--------------------+----------------+------+------------+
| ob_refcnt          | Py_ssize_t     | 8    | 3221225472 |
| ob_type            | PyTypeObject * | 8    | 0xa9a600   |
| ob_digit           | digit[]        | 4    | 0xad7e88   |
| lv_tag             | uintptr_t      | 8    | 12         |
+--------------------+----------------+------+------------+
| digit_size         |                |      | 4          |
| ndigits            |                |      | 1          |
| layout             |                |      | compact    |
| bits_per_digit     |                |      | 30         |
| sign               |                |      | 0          |
| lv_tag_digit_count |                |      | 1          |
| lv_tag_sign_bits   |                |      | 0          |
+--------------------+----------------+------+------------+
| total_size         |                | 28   |            |
+--------------------+----------------+------+------------+

     +------------------+
     | digit[] ob_digit |
+---++------------------+
| n || digit            |
+---++------------------+
| 0 || 1                |
+---++------------------+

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
  *ob_item[0]                                              a => 1
  _info_ptr                                   0x7395d1521980 => 0x7395d161a0c0
  _info_ptr_ob_item                           0x7395d15219a0 => 0x7395d161a0e0
  _info_tsize_ob_item_table                               16 => 8
  ob_hash                                  0x8eeb2b67a2280e1 => 0xa3cb0227e5be44b1
  ob_item[0]                                        0xae82f0 => 0xad7e70
  ob_size                                                  2 => 1
Iterable item removed:
  *ob_item[1]                                              b
  ob_item[1]                                        0xae8320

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
From: {'e', 'l', 'o', 'n', 'm'}
To:   {1, 'e', 'l', 'o', 'n', 'm'}

Values changed:
  _info_values_table[1]                             NULL => 1
  fill                                                 5 => 6
  ob_refcnt                                            4 => 2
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
  hash = 0x46d97c1ba8479979
  mask = 0x7 (dk_size = 8)
  initial i = hash & mask = 1
  initial perturb = hash & 0xffffffffffffffff = 0x46d97c1ba8479979
  next_i = (5 * i + 1 + perturb) & mask

+------------------------------------------------------------------------+
|                             Probing steps                              |
+---+---+-----------+----------------------------------------------------+
| n | i | perturb   | comment                                            |
+---+---+-----------+----------------------------------------------------+
| 0 | 1 | 0x46d97c1 | ix = dk_indices[1] = 0                             |
|   |   | ba8479979 | dk_entries[0].hash = 0x1 differs from              |
|   |   |           | 0x46d97c1ba8479979                                 |
|   |   |           | next_perturb = 0x46d97c1ba8479979 >> 5 =           |
|   |   |           | 0x236cbe0dd423ccb                                  |
|   |   |           | next_i = (5*1 + 1 + 0x236cbe0dd423ccb) & 0x7 = 1   |
|   |   |           | HASH_DIFFERS => continue probing                   |
+---+---+-----------+----------------------------------------------------+
| 1 | 1 | 0x236cbe0 | ix = dk_indices[1] = 0                             |
|   |   | dd423ccb  | dk_entries[0].hash = 0x1 differs from              |
|   |   |           | 0x46d97c1ba8479979                                 |
|   |   |           | next_perturb = 0x236cbe0dd423ccb >> 5 =            |
|   |   |           | 0x11b65f06ea11e6                                   |
|   |   |           | next_i = (5*1 + 1 + 0x11b65f06ea11e6) & 0x7 = 4    |
|   |   |           | HASH_DIFFERS => continue probing                   |
+---+---+-----------+----------------------------------------------------+
| 2 | 4 | 0x11b65f0 | ix = dk_indices[4] = -1 (EMPTY)                    |
|   |   | 6ea11e6   | KEY_NOT_FOUND                                      |
+---+---+-----------+----------------------------------------------------+

From: {1: 10}
To:   {1: 10, 'a': 20}

Values changed:
  *ma_keys->dk_entries[1]                                  NULL => {'me_key': 'a', 'me_value':...
  INFO: ma_keys->dk_indices[4]                            EMPTY => 1
  ma_keys->dk_entries[1]                                   NULL => {'me_hash': 510524811083039...
  ma_keys->dk_indices[4]                                     -1 => 1
  ma_keys->dk_nentries                                        1 => 2
  ma_keys->dk_usable                                          4 => 3
  ma_used                                                     1 => 2
  ob_refcnt                                                   4 => 2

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
