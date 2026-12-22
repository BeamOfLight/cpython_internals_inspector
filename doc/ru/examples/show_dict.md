[English](../../en/examples/show_dict.md) | [Русский](show_dict.md)

# Примеры словаря

У `dict` три режима хранения: `GENERAL` (нестроковые ключи), `UNICODE`
(все ключи — строки) и `SPLIT` (общие ключи для `__dict__` экземпляра).
Режим виден в `dk_kind` (число) и в строке метаданных `dk_kind`
(`GENERAL`/`UNICODE`/`SPLIT`). Примеры ниже показывают все три режима.

О значении полей `_info_*` и разделителе `||` в таблицах массивов см.
[Условные обозначения](../legend.md).

## General-режим

`{1: 1}` использует целочисленный ключ, поэтому словарь в режиме
`GENERAL`. Обратите внимание:

- `dk_kind = 0` и строка метаданных `dk_kind = GENERAL`.
- `dk_entries_elem_size = 24`, потому что `PyDictKeyEntry` хранит
  `me_hash`, `me_key` и `me_value`.
- В `dk_entries` есть колонка `hash`: хэш хранится в записи.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_dict_general/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show({1:1})
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_dict_general/0_out_py314.tmpl -->
```
type: dict
ptr: 0x757be929acc0
repr: {1: 1}

+--------------------------------------------------------------+
|                     PyDictObject *object                     |
+-----------------+--------------------+------+----------------+
| field           | type               | size | value          |
+-----------------+--------------------+------+----------------+
| ma_used         | Py_ssize_t         | 8    | 1              |
| _ma_watcher_tag | uint64_t           | 8    | 0              |
| ma_keys         | PyDictKeysObject * | 8    | 0x757be8a532d0 |
| ma_values       | PyDictValues *     | 8    | NULL           |
+-----------------+--------------------+------+----------------+
| total           |                    | 32   |                |
+-----------------+--------------------+------+----------------+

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
| dk_indices           | char[]     | 32   | 0x757be8a532f0 |
+----------------------+------------+------+----------------+
| dk_indices_elem_size |            |      | 1              |
| dk_kind              |            |      | GENERAL        |
| dk_size              |            |      | 8              |
| dk_index_bytes       |            |      | 8              |
+----------------------+------------+------+----------------+
| total                |            | 63   |                |
+----------------------+------------+------+----------------+

+------------------------------+
|        PyDictKeyEntry        |
+----------+------------+------+
| field    | type       | size |
+----------+------------+------+
| me_hash  | Py_hash_t  | 8    |
| me_key   | PyObject * | 8    |
| me_value | PyObject * | 8    |
+----------+------------+------+
| total    |            | 24   |
+----------+------------+------+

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
| 0 ||   0x1   | 0xad7e70 | 0xad7e70 ||    1    |     1     |
+---++---------+----------+----------++---------+-----------+

```
<!-- docsub: end #code -->

В `dk_indices` один слот содержит `0` (индекс единственной записи),
остальные — `EMPTY`. Этот слот указывает на `dk_entries[0]`, где есть
колонка `hash` (хэш ключа), `me_key` и `me_value` (адреса), а также
колонки метаданных `*me_key` и `*me_value` (разыменованные значения).
Для `{1: 1}` оба разыменованных значения равны `1`.

## Unicode-режим

`dict(a=1)` использует строковый ключ, поэтому словарь в режиме
`UNICODE`. Обратите внимание:

- `dk_kind = 1` и строка метаданных `dk_kind = UNICODE`.
- `dk_entries_elem_size = 16`, потому что `PyDictUnicodeEntry` хранит
  только `me_key` и `me_value` — хэш кэшируется внутри объекта `str`.
- В `dk_entries` нет колонки `hash`, но есть `hash_from_key`: хэш
  вычисляется из ключа на лету.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_dict_unicode/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show(dict(a=1))
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_dict_unicode/0_out_py314.tmpl -->
```
type: dict
ptr: 0x7e7778c267c0
repr: {'a': 1}

+--------------------------------------------------------------+
|                     PyDictObject *object                     |
+-----------------+--------------------+------+----------------+
| field           | type               | size | value          |
+-----------------+--------------------+------+----------------+
| ma_used         | Py_ssize_t         | 8    | 1              |
| _ma_watcher_tag | uint64_t           | 8    | 0              |
| ma_keys         | PyDictKeysObject * | 8    | 0x7e7777f379b0 |
| ma_values       | PyDictValues *     | 8    | NULL           |
+-----------------+--------------------+------+----------------+
| total           |                    | 32   |                |
+-----------------+--------------------+------+----------------+

+-----------------------------------------------------------+
|                 PyDictKeysObject *ma_keys                 |
+----------------------+------------+------+----------------+
| field                | type       | size | value          |
+----------------------+------------+------+----------------+
| dk_refcnt            | Py_ssize_t | 8    | 1              |
| dk_log2_size         | uint8_t    | 1    | 3              |
| dk_log2_index_bytes  | uint8_t    | 1    | 3              |
| dk_kind              | uint8_t    | 1    | 1              |
| dk_version           | uint32_t   | 4    | 0              |
| dk_usable            | Py_ssize_t | 8    | 4              |
| dk_nentries          | Py_ssize_t | 8    | 1              |
| dk_indices           | char[]     | 24   | 0x7e7777f379d0 |
+----------------------+------------+------+----------------+
| dk_indices_elem_size |            |      | 1              |
| dk_kind              |            |      | UNICODE        |
| dk_size              |            |      | 8              |
| dk_index_bytes       |            |      | 8              |
+----------------------+------------+------+----------------+
| total                |            | 55   |                |
+----------------------+------------+------+----------------+

+------------------------------+
|      PyDictUnicodeEntry      |
+----------+------------+------+
| field    | type       | size |
+----------+------------+------+
| me_key   | PyObject * | 8    |
| me_value | PyObject * | 8    |
+----------+------------+------+
| total    |            | 16   |
+----------+------------+------+

     +------------+
     |  int8_t[]  |
     | dk_indices |
+---++------------+
| n || ix         |
+---++------------+
| 0 || 0          |
| 1 || EMPTY      |
| 2 || EMPTY      |
| 3 || EMPTY      |
| 4 || EMPTY      |
| 5 || EMPTY      |
| 6 || EMPTY      |
| 7 || EMPTY      |
+---++------------+

     +---------------------------------+
     | PyDictUnicodeEntry[] dk_entries |
+---++----------------+----------------++---------+-----------+--------------------+
| n ||     me_key     |    me_value    || *me_key | *me_value |   hash_from_key    |
+---++----------------+----------------++---------+-----------+--------------------+
| 0 ||    0xae82f0    |    0xad7e70    ||    a    |     1     | 0x46d9605cc5219af0 |
+---++----------------+----------------++---------+-----------+--------------------+

```
<!-- docsub: end #code -->

`hash_from_key` вычисляется инспектором через `hash(me_key)`, потому
что `PyDictUnicodeEntry` не хранит хэш. Колонки `*me_key` и `*me_value`
показывают разыменованные ключ и значение: `a` и `1`.

## Split-режим

`vars(obj)` возвращает `__dict__` экземпляра, который использует
таблицу `SPLIT`: ключи общие для всех экземпляров `MyClass`, а значения
хранятся у каждого экземпляра свои. Обратите внимание:

- `dk_kind = 2` и строка метаданных `dk_kind = SPLIT`.
- `dk_refcnt` больше `1`: keys-объект разделяется между `__dict__`
  экземпляра и, возможно, собственным словарём класса.
- `dk_log2_size = 6`: таблица имеет `2**6 = 64` слота, потому что
  split-таблицы выделяются с запасом под все атрибуты класса (до 30).
- `dk_indices` разбит инспектором на четыре таблицы, потому что 64
  слота не помещаются в одну колонку; у каждой таблицы своя пара
  `n || ix`.
- В `dk_entries` у всех записей `me_value = NULL`: в режиме `SPLIT`
  значения не хранятся в `dk_entries`, они хранятся в
  `ma_values.values`.
- `ma_values` присутствует (не `NULL`): показаны `capacity`, `size`,
  `embedded`, `valid` и параллельные списки `values` (адреса) и
  `_info_values_values` (реальные значения).

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_dict_split/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

class MyClass:
    def __init__(self, a, b):
        self.a = a
        self.b = b
obj = MyClass(1, 2)

cii.show(vars(obj))
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_dict_split/0_out_py314.tmpl -->
```
type: dict
ptr: 0x7f6eb6c9acc0
repr: {'a': 1, 'b': 2}

+--------------------------------------------------------------+
|                     PyDictObject *object                     |
+-----------------+--------------------+------+----------------+
| field           | type               | size | value          |
+-----------------+--------------------+------+----------------+
| ma_used         | Py_ssize_t         | 8    | 2              |
| _ma_watcher_tag | uint64_t           | 8    | 0              |
| ma_keys         | PyDictKeysObject * | 8    | 0x3f612980     |
| ma_values       | PyDictValues *     | 8    | 0x7f6eb6c8b780 |
+-----------------+--------------------+------+----------------+
| total           |                    | 32   |                |
+-----------------+--------------------+------+----------------+

+-------------------------------------------------------+
|               PyDictKeysObject *ma_keys               |
+----------------------+------------+------+------------+
| field                | type       | size | value      |
+----------------------+------------+------+------------+
| dk_refcnt            | Py_ssize_t | 8    | 2          |
| dk_log2_size         | uint8_t    | 1    | 6          |
| dk_log2_index_bytes  | uint8_t    | 1    | 6          |
| dk_kind              | uint8_t    | 1    | 2          |
| dk_version           | uint32_t   | 4    | 0          |
| dk_usable            | Py_ssize_t | 8    | 27         |
| dk_nentries          | Py_ssize_t | 8    | 2          |
| dk_indices           | char[]     | 96   | 0x3f6129a0 |
+----------------------+------------+------+------------+
| dk_indices_elem_size |            |      | 1          |
| dk_kind              |            |      | SPLIT      |
| dk_size              |            |      | 64         |
| dk_index_bytes       |            |      | 64         |
+----------------------+------------+------+------------+
| total                |            | 127  |            |
+----------------------+------------+------+------------+

+------------------------------+
|      PyDictUnicodeEntry      |
+----------+------------+------+
| field    | type       | size |
+----------+------------+------+
| me_key   | PyObject * | 8    |
| me_value | PyObject * | 8    |
+----------+------------+------+
| total    |            | 16   |
+----------+------------+------+

      +------------+      +------------+      +------------+      +------------+
      |  int8_t[]  |      |  int8_t[]  |      |  int8_t[]  |      |  int8_t[]  |
      | dk_indices |      | dk_indices |      | dk_indices |      | dk_indices |
+----++------------++----++------------++----++------------++----++------------+
| n  || ix         || n  || ix         || n  || ix         || n  || ix         |
+----++------------++----++------------++----++------------++----++------------+
| 0  || EMPTY      || 16 || EMPTY      || 32 || EMPTY      || 48 || EMPTY      |
| 1  || EMPTY      || 17 || EMPTY      || 33 || EMPTY      || 49 || EMPTY      |
| 2  || EMPTY      || 18 || EMPTY      || 34 || EMPTY      || 50 || EMPTY      |
| 3  || EMPTY      || 19 || EMPTY      || 35 || EMPTY      || 51 || EMPTY      |
| 4  || EMPTY      || 20 || EMPTY      || 36 || EMPTY      || 52 || EMPTY      |
| 5  || EMPTY      || 21 || EMPTY      || 37 || EMPTY      || 53 || EMPTY      |
| 6  || EMPTY      || 22 || EMPTY      || 38 || EMPTY      || 54 || EMPTY      |
| 7  || EMPTY      || 23 || EMPTY      || 39 || EMPTY      || 55 || EMPTY      |
| 8  || EMPTY      || 24 || EMPTY      || 40 || EMPTY      || 56 || 1          |
| 9  || EMPTY      || 25 || EMPTY      || 41 || EMPTY      || 57 || EMPTY      |
| 10 || EMPTY      || 26 || EMPTY      || 42 || EMPTY      || 58 || EMPTY      |
| 11 || EMPTY      || 27 || EMPTY      || 43 || EMPTY      || 59 || EMPTY      |
| 12 || EMPTY      || 28 || EMPTY      || 44 || EMPTY      || 60 || EMPTY      |
| 13 || EMPTY      || 29 || EMPTY      || 45 || EMPTY      || 61 || 0          |
| 14 || EMPTY      || 30 || EMPTY      || 46 || EMPTY      || 62 || EMPTY      |
| 15 || EMPTY      || 31 || EMPTY      || 47 || EMPTY      || 63 || EMPTY      |
+----++------------++----++------------++----++------------++----++------------+

     +---------------------------------+
     | PyDictUnicodeEntry[] dk_entries |
+---++----------------+----------------++---------+-----------+---------------------+
| n ||     me_key     |    me_value    || *me_key | *me_value |    hash_from_key    |
+---++----------------+----------------++---------+-----------+---------------------+
| 0 ||    0xae82f0    |      NULL      ||    a    |           |  0x3781e21e3fce4e7d |
| 1 ||    0xae8320    |      NULL      ||    b    |           | -0x27748d39d1f69e08 |
+---++----------------+----------------++---------+-----------+---------------------+

+-----------------------------------------------+
|            PyDictValues *ma_values            |
+----------+------------+------+----------------+
| field    | type       | size | value          |
+----------+------------+------+----------------+
| capacity | uint8_t    | 1    | 29             |
| size     | uint8_t    | 1    | 2              |
| embedded | uint8_t    | 1    | 1              |
| valid    | uint8_t    | 1    | 1              |
| values   | PyObject * | 0    | 0x7f6eb6c8b788 |
+----------+------------+------+----------------+
| total    |            | 4    |                |
+----------+------------+------+----------------+

     +------------------+
     | PyObject *values |
+---++------------------++------+
| n ||       ptr        || *ptr |
+---++------------------++------+
| 0 ||     0xad7e70     ||  1   |
| 1 ||     0xad7e90     ||  2   |
+---++------------------++------+

```
<!-- docsub: end #code -->

В `ma_values` `capacity` больше `size`: блок может хранить больше
значений, чем используется сейчас. В `values` по одному адресу на
используемый слот, в `_info_values_values` — разыменованные значения
(`1` и `2` для `MyClass(1, 2)`). В таблице `dk_entries` у записей
`me_value = NULL`, потому что split-записи не хранят значения — это не
ошибка, а то, как работает режим `SPLIT`.

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md) — оглавление документации.
- [Условные обозначения](../legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
