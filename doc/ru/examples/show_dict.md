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
ptr: 0x76aa99d9ec80
repr: {1: 1}

+----------------------------------------------------------------------------------+
|                               PyDictObject *object                               |
+--------------------+-----------+----------------+--------------------------------+
| type               | field     | value          | comment                        |
+--------------------+-----------+----------------+--------------------------------+
| Py_ssize_t         | ma_used   | 1              | Number of items in the         |
|                    |           |                | dictionary.                    |
| PyDictKeysObject * | ma_keys   | 0x76aa98b01070 | Shared keys/indices/entries    |
|                    |           |                | table.                         |
| PyDictValues *     | ma_values | NULL           | Per-instance values for split  |
|                    |           |                | dicts, NULL for combined.      |
+--------------------+-----------+----------------+--------------------------------+

+-------------------------------------------------------------------------------------+
|                              PyDictKeysObject *ma_keys                              |
+------------+----------------------+----------------+--------------------------------+
| type       | field                | value          | comment                        |
+------------+----------------------+----------------+--------------------------------+
| Py_ssize_t | dk_refcnt            | 1              | How many dicts currently share |
|            |                      |                | this keys object.              |
| uint8_t    | dk_log2_size         | 3              | Logarithmic size of the hash   |
|            |                      |                | table (dk_indices).            |
| uint8_t    | dk_log2_index_bytes  | 3              | Logarithmic size of the hash   |
|            |                      |                | table (dk_indices) by bytes.   |
| uint8_t    | dk_kind              | 0              | Kind of keys: 0 / 1 / 2        |
| uint32_t   | dk_version           | 0              | Version number. Reset to 0 by  |
|            |                      |                | any modification to keys.      |
| Py_ssize_t | dk_usable            | 4              | Number of usable entries in    |
|            |                      |                | dk_entries.                    |
| Py_ssize_t | dk_nentries          | 1              | Number of used entries in      |
|            |                      |                | dk_entries.                    |
| char[]     | dk_indices           | 0x76aa98b01090 | Actual hash table of dk_size   |
|            |                      |                | entries. It holds indices in   |
|            |                      |                | dk_entries, or DKIX_EMPTY(-1)  |
|            |                      |                | or DKIX_DUMMY(-2).             |
|            |                      |                | PyDictKeyEntry or              |
|            |                      |                | PyDictUnicodeEntry             |
|            |                      |                | dk_entries[] array follows     |
+------------+----------------------+----------------+--------------------------------+
|            | dk_indices_elem_size | 1              | Size of an element in bytes    |
|            |                      |                | within the dk_indices array    |
|            | dk_entries_elem_size | 24             | Size of an element in bytes    |
|            |                      |                | within the dk_entries array    |
|            | dk_kind              | GENERAL        | Text version of dk_kind:       |
|            |                      |                | GENERAL / UNICODE / SPLIT      |
|            | dk_size              | 8              | 1 << dk_log2_size              |
|            | dk_index_bytes       | 8              | 1 << dk_log2_index_bytes       |
+------------+----------------------+----------------+--------------------------------+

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

     +-----------------------------+
     | PyDictKeyEntry[] dk_entries |
+---++------+----------+-----------++---------+-----------+
| n || hash |  me_key  |  me_value || *me_key | *me_value |
+---++------+----------+-----------++---------+-----------+
| 0 || 0x1  | 0xad7e70 |  0xad7e70 ||    1    |     1     |
+---++------+----------+-----------++---------+-----------+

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
ptr: 0x7b6f11322800
repr: {'a': 1}

+----------------------------------------------------------------------------------+
|                               PyDictObject *object                               |
+--------------------+-----------+----------------+--------------------------------+
| type               | field     | value          | comment                        |
+--------------------+-----------+----------------+--------------------------------+
| Py_ssize_t         | ma_used   | 1              | Number of items in the         |
|                    |           |                | dictionary.                    |
| PyDictKeysObject * | ma_keys   | 0x7b6f1022d030 | Shared keys/indices/entries    |
|                    |           |                | table.                         |
| PyDictValues *     | ma_values | NULL           | Per-instance values for split  |
|                    |           |                | dicts, NULL for combined.      |
+--------------------+-----------+----------------+--------------------------------+

+-------------------------------------------------------------------------------------+
|                              PyDictKeysObject *ma_keys                              |
+------------+----------------------+----------------+--------------------------------+
| type       | field                | value          | comment                        |
+------------+----------------------+----------------+--------------------------------+
| Py_ssize_t | dk_refcnt            | 1              | How many dicts currently share |
|            |                      |                | this keys object.              |
| uint8_t    | dk_log2_size         | 3              | Logarithmic size of the hash   |
|            |                      |                | table (dk_indices).            |
| uint8_t    | dk_log2_index_bytes  | 3              | Logarithmic size of the hash   |
|            |                      |                | table (dk_indices) by bytes.   |
| uint8_t    | dk_kind              | 1              | Kind of keys: 0 / 1 / 2        |
| uint32_t   | dk_version           | 0              | Version number. Reset to 0 by  |
|            |                      |                | any modification to keys.      |
| Py_ssize_t | dk_usable            | 4              | Number of usable entries in    |
|            |                      |                | dk_entries.                    |
| Py_ssize_t | dk_nentries          | 1              | Number of used entries in      |
|            |                      |                | dk_entries.                    |
| char[]     | dk_indices           | 0x7b6f1022d050 | Actual hash table of dk_size   |
|            |                      |                | entries. It holds indices in   |
|            |                      |                | dk_entries, or DKIX_EMPTY(-1)  |
|            |                      |                | or DKIX_DUMMY(-2).             |
|            |                      |                | PyDictKeyEntry or              |
|            |                      |                | PyDictUnicodeEntry             |
|            |                      |                | dk_entries[] array follows     |
+------------+----------------------+----------------+--------------------------------+
|            | dk_indices_elem_size | 1              | Size of an element in bytes    |
|            |                      |                | within the dk_indices array    |
|            | dk_entries_elem_size | 16             | Size of an element in bytes    |
|            |                      |                | within the dk_entries array    |
|            | dk_kind              | UNICODE        | Text version of dk_kind:       |
|            |                      |                | GENERAL / UNICODE / SPLIT      |
|            | dk_size              | 8              | 1 << dk_log2_size              |
|            | dk_index_bytes       | 8              | 1 << dk_log2_index_bytes       |
+------------+----------------------+----------------+--------------------------------+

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

     +---------------------------------+
     | PyDictUnicodeEntry[] dk_entries |
+---++----------------+----------------++---------+-----------+---------------------+
| n ||     me_key     |    me_value    || *me_key | *me_value |    hash_from_key    |
+---++----------------+----------------++---------+-----------+---------------------+
| 0 ||    0xae82f0    |    0xad7e70    ||    a    |     1     | -0x4bc3bf511bd25de7 |
+---++----------------+----------------++---------+-----------+---------------------+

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
ptr: 0x7a7d3229acc0
repr: {'a': 1, 'b': 2}

+----------------------------------------------------------------------------------+
|                               PyDictObject *object                               |
+--------------------+-----------+----------------+--------------------------------+
| type               | field     | value          | comment                        |
+--------------------+-----------+----------------+--------------------------------+
| Py_ssize_t         | ma_used   | 2              | Number of items in the         |
|                    |           |                | dictionary.                    |
| PyDictKeysObject * | ma_keys   | 0x7cf9d20      | Shared keys/indices/entries    |
|                    |           |                | table.                         |
| PyDictValues *     | ma_values | 0x7a7d3228b780 | Per-instance values for split  |
|                    |           |                | dicts, NULL for combined.      |
+--------------------+-----------+----------------+--------------------------------+

+--------------------------------------------------------------------------------+
|                           PyDictKeysObject *ma_keys                            |
+------------+----------------------+-----------+--------------------------------+
| type       | field                | value     | comment                        |
+------------+----------------------+-----------+--------------------------------+
| Py_ssize_t | dk_refcnt            | 2         | How many dicts currently share |
|            |                      |           | this keys object.              |
| uint8_t    | dk_log2_size         | 6         | Logarithmic size of the hash   |
|            |                      |           | table (dk_indices).            |
| uint8_t    | dk_log2_index_bytes  | 6         | Logarithmic size of the hash   |
|            |                      |           | table (dk_indices) by bytes.   |
| uint8_t    | dk_kind              | 2         | Kind of keys: 0 / 1 / 2        |
| uint32_t   | dk_version           | 0         | Version number. Reset to 0 by  |
|            |                      |           | any modification to keys.      |
| Py_ssize_t | dk_usable            | 27        | Number of usable entries in    |
|            |                      |           | dk_entries.                    |
| Py_ssize_t | dk_nentries          | 2         | Number of used entries in      |
|            |                      |           | dk_entries.                    |
| char[]     | dk_indices           | 0x7cf9d40 | Actual hash table of dk_size   |
|            |                      |           | entries. It holds indices in   |
|            |                      |           | dk_entries, or DKIX_EMPTY(-1)  |
|            |                      |           | or DKIX_DUMMY(-2).             |
|            |                      |           | PyDictKeyEntry or              |
|            |                      |           | PyDictUnicodeEntry             |
|            |                      |           | dk_entries[] array follows     |
+------------+----------------------+-----------+--------------------------------+
|            | dk_indices_elem_size | 1         | Size of an element in bytes    |
|            |                      |           | within the dk_indices array    |
|            | dk_entries_elem_size | 16        | Size of an element in bytes    |
|            |                      |           | within the dk_entries array    |
|            | dk_kind              | SPLIT     | Text version of dk_kind:       |
|            |                      |           | GENERAL / UNICODE / SPLIT      |
|            | dk_size              | 64        | 1 << dk_log2_size              |
|            | dk_index_bytes       | 64        | 1 << dk_log2_index_bytes       |
+------------+----------------------+-----------+--------------------------------+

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
| 8  || EMPTY      || 24 || EMPTY      || 40 || EMPTY      || 56 || 0          |
| 9  || EMPTY      || 25 || EMPTY      || 41 || EMPTY      || 57 || EMPTY      |
| 10 || EMPTY      || 26 || 1          || 42 || EMPTY      || 58 || EMPTY      |
| 11 || EMPTY      || 27 || EMPTY      || 43 || EMPTY      || 59 || EMPTY      |
| 12 || EMPTY      || 28 || EMPTY      || 44 || EMPTY      || 60 || EMPTY      |
| 13 || EMPTY      || 29 || EMPTY      || 45 || EMPTY      || 61 || EMPTY      |
| 14 || EMPTY      || 30 || EMPTY      || 46 || EMPTY      || 62 || EMPTY      |
| 15 || EMPTY      || 31 || EMPTY      || 47 || EMPTY      || 63 || EMPTY      |
+----++------------++----++------------++----++------------++----++------------+

     +---------------------------------+
     | PyDictUnicodeEntry[] dk_entries |
+---++----------------+----------------++---------+-----------+---------------------+
| n ||     me_key     |    me_value    || *me_key | *me_value |    hash_from_key    |
+---++----------------+----------------++---------+-----------+---------------------+
| 0 ||    0xae82f0    |      NULL      ||    a    |           | -0x278b462a135b4848 |
| 1 ||    0xae8320    |      NULL      ||    b    |           |  -0xddbd69124bcb8a6 |
+---++----------------+----------------++---------+-----------+---------------------+

+-----------------------------------------------------------------------------------+
|                              PyDictValues *ma_values                              |
+------------+----------+----------------+------------------------------------------+
| type       | field    | value          | comment                                  |
+------------+----------+----------------+------------------------------------------+
| uint8_t    | capacity | 29             | Maximum number of values this array can  |
|            |          |                | hold.                                    |
| uint8_t    | size     | 2              | Number of values actually in use (<=     |
|            |          |                | capacity).                               |
| uint8_t    | embedded | 1              | 1 if values[] is inline in this block, 0 |
|            |          |                | if separate.                             |
| uint8_t    | valid    | 1              | 1 if the values array is in a consistent |
|            |          |                | state.                                   |
| PyObject * | values   | 0x7a7d3228b788 | Flexible array of value pointers         |
|            |          |                | (values[0..size-1]).                     |
+------------+----------+----------------+------------------------------------------+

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
