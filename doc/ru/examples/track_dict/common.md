[English](common.md) | [Русский](../../../ru/examples/dict_tracker/common.md)

# Общие примеры с трекером DictTracker

## 1. Подготовка данных

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

d = cii.DictTracker(dict(one=1))
d["tmp"] = 2
```
<!-- docsub: end #code -->

Вывод:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/0_out_py314.tmpl -->
```
Probing for key 'tmp'
  hash = 0x23823dcede0c8a12
  mask = 0x7 (dk_size = 8)
  initial i = hash & mask = 2
  initial perturb = hash & 0xffffffffffffffff = 0x23823dcede0c8a12
  next_i = (5 * i + 1 + perturb) & mask

+-----------------------------------------------------+
|                    Probing steps                    |
+---+---+-----------+---------------------------------+
| n | i | perturb   | comment                         |
+---+---+-----------+---------------------------------+
| 0 | 2 | 0x23823dc | ix = dk_indices[2] = -1 (EMPTY) |
|   |   | ede0c8a12 | KEY_NOT_FOUND                   |
+---+---+-----------+---------------------------------+

From: {'one': 1}
To:   {'one': 1, 'tmp': 2}

Values changed:
  INFO: ma_keys->dk_indices[2]                            EMPTY => 1
  ma_keys->dk_indices[2]                                     -1 => 1
  ma_keys->dk_nentries                                        1 => 2
  ma_keys->dk_usable                                          4 => 3
  ma_used                                                     1 => 2
Iterable item added:
  *ma_keys->dk_entries[1]        {'me_key': 'tmp', 'me_value': 2}
  ma_keys->dk_entries[1]         {'me_key': 133727775768864, 'me_value': 11370128}

```
<!-- docsub: end #code -->

## 2. Добавление элемента

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/1_code_py314.tmpl -->
```python
d[1] = 1
```
<!-- docsub: end #code -->

Вывод:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/1_out_py314.tmpl -->
```
Probing for key 1
  hash = 0x1
  mask = 0x7 (dk_size = 8)
  initial i = hash & mask = 1
  initial perturb = hash & 0xffffffffffffffff = 0x1
  next_i = (5 * i + 1 + perturb) & mask

+---------------------------------------------------+
|                   Probing steps                   |
+---+---+---------+---------------------------------+
| n | i | perturb | comment                         |
+---+---+---------+---------------------------------+
| 0 | 1 | 0x1     | ix = dk_indices[1] = -1 (EMPTY) |
|   |   |         | KEY_NOT_FOUND                   |
+---+---+---------+---------------------------------+

From: {'one': 1, 'tmp': 2}
To:   {'one': 1, 'tmp': 2, 1: 1}

Values changed:
  INFO: ma_keys->dk_indices[1]                                  EMPTY => 2
  INFO: ma_keys->dk_kind                                      UNICODE => GENERAL
  _info_ptr_ma_keys                                    0x799feb894fb0 => 0x799feb72dcf0
  ma_keys->dk_indices[1]                                           -1 => 2
  ma_keys->dk_kind                                                  1 => 0
  ma_keys->dk_nentries                                              2 => 3
  ma_keys->dk_usable                                                3 => 2
  ma_keys._info_dk_entries_elem_size                               16 => 24
  ma_keys._info_dk_entries_elem_type               PyDictUnicodeEntry => PyDictKeyEntry
  ma_keys._info_ptr_dk_indices                         0x799feb894fd0 => 0x799feb72dd10
  ma_used                                                           2 => 3
Iterable item added:
  *ma_keys->dk_entries[2]                {'me_key': 1, 'me_value': 1}
  ma_keys->dk_entries[2]               {'hash': 1, 'me_key': 11370096, 'me_value': 11370096}
Dictionary item added:
  ma_keys->dk_entries[0].hash
  ma_keys->dk_entries[1].hash

```
<!-- docsub: end #code -->

## 3. Смотрим состояние

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/2_code_py314.tmpl -->
```python
d.show()
```
<!-- docsub: end #code -->

Вывод:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/2_out_py314.tmpl -->
```
type: dict
ptr: 0x799fec91e8c0
repr: {'one': 1, 'tmp': 2, 1: 1}

+----------------------------------------------------------------------------------------+
|                                  PyDictObject *object                                  |
+--------------------+-----------+------------+------------------------------------------+
| type               | field     | value      | comment                                  |
+--------------------+-----------+------------+------------------------------------------+
| Py_ssize_t         | ma_used   | 3          | Number of items in the dictionary.       |
| PyDictKeysObject * | ma_keys   | 0x799feb72 | Shared keys/indices/entries table.       |
|                    |           | dcf0       |                                          |
| PyDictValues *     | ma_values | NULL       | Per-instance values for split dicts,     |
|                    |           |            | NULL for combined.                       |
+--------------------+-----------+------------+------------------------------------------+

+------------------------------------------------------------------------------------+
|                             PyDictKeysObject *ma_keys                              |
+------------+---------------+------------+------------------------------------------+
| type       | field         | value      | comment                                  |
+------------+---------------+------------+------------------------------------------+
| Py_ssize_t | dk_refcnt     | 1          | How many dicts currently share this keys |
|            |               |            | object.                                  |
| uint8_t    | dk_log2_size  | 3          | Logarithmic size of the hash table       |
|            |               |            | (dk_indices). Size = 8                   |
| uint8_t    | dk_log2_index | 3          | Logarithmic size of the hash table       |
|            | _bytes        |            | (dk_indices) by bytes. Size = 8          |
| uint8_t    | dk_kind       | 0          | Kind of keys: GENERAL                    |
| uint32_t   | dk_version    | 0          | Version number. Reset to 0 by any        |
|            |               |            | modification to keys.                    |
| Py_ssize_t | dk_usable     | 2          | Number of usable entries in dk_entries.  |
| Py_ssize_t | dk_nentries   | 3          | Number of used entries in dk_entries.    |
| char[]     | dk_indices    | 0x799feb72 | Actual hash table of dk_size entries. It |
|            |               | dd10       | holds indices                            |
|            |               |            | in dk_entries, or DKIX_EMPTY(-1) or      |
|            |               |            | DKIX_DUMMY(-2)                           |
|            |               |            | PyDictKeyEntry or PyDictUnicodeEntry     |
|            |               |            | dk_entries[] array follows               |
+------------+---------------+------------+------------------------------------------+

+---------------------+
| int8_t[] dk_indices |
+--------+------------+
| n_0    | ix_0       |
+--------+------------+
| 0      | EMPTY      |
| 1      | 2          |
| 2      | 1          |
| 3      | EMPTY      |
| 4      | EMPTY      |
| 5      | 0          |
| 6      | EMPTY      |
| 7      | EMPTY      |
+--------+------------+

     +-------------------------------------------------+
     |           PyDictKeyEntry[] dk_entries           |
+---++---------------------+----------------+----------++---------+-----------+
| n ||         hash        |     me_key     | me_value || *me_key | *me_value |
+---++---------------------+----------------+----------++---------+-----------+
| 0 || -0x6a92190c129e7693 | 0x799fec9240c0 | 0xad7e70 ||   one   |     1     |
| 1 ||  0x23823dcede0c8a12 | 0x799fec924120 | 0xad7e90 ||   tmp   |     2     |
| 2 ||         0x1         |    0xad7e70    | 0xad7e70 ||    1    |     1     |
+---++---------------------+----------------+----------++---------+-----------+

```
<!-- docsub: end #code -->

## 4. Извлекаем элемент

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/3_code_py314.tmpl -->
```python
d.pop("tmp")
```
<!-- docsub: end #code -->

Вывод:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/3_out_py314.tmpl -->
```
From: {'one': 1, 'tmp': 2, 1: 1}
To:   {'one': 1, 1: 1}

Values changed:
  *ma_keys->dk_entries[1]        {'me_key': 'tmp', 'me_value... => NULL
  INFO: ma_keys->dk_indices[2]                                1 => DUMMY
  ma_keys->dk_entries[1]         {'hash': 255867549699778408... => NULL
  ma_keys->dk_indices[2]                                      1 => -2
  ma_used                                                     3 => 2

```
<!-- docsub: end #code -->

## 5. Очищаем словарь

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/4_code_py314.tmpl -->
```python
d.clear()
```
<!-- docsub: end #code -->

Вывод:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/4_out_py314.tmpl -->
```
From: {'one': 1, 1: 1}
To:   {}

Values changed:
  INFO: ma_keys->dk_indices_elem_size                                1 => 8
  INFO: ma_keys->dk_indices_elem_type                           int8_t => int64_t
  INFO: ma_keys->dk_kind                                       GENERAL => UNICODE
  _info_ptr_ma_keys                                     0x799feb72dcf0 => 0xaab7c0
  ma_keys->dk_kind                                                   0 => 1
  ma_keys->dk_log2_size                                              3 => 0
  ma_keys->dk_nentries                                               3 => 0
  ma_keys->dk_refcnt                                                 1 => -9223372036854775808
  ma_keys->dk_usable                                                 2 => 0
  ma_keys->dk_version                                                0 => 1
  ma_keys._info_dk_entries_elem_size                                24 => 16
  ma_keys._info_dk_entries_elem_type                    PyDictKeyEntry => PyDictUnicodeEntry
  ma_keys._info_ptr_dk_indices                          0x799feb72dd10 => 0xaab7e0
  ma_used                                                            2 => 0
Iterable item removed:
  *ma_keys->dk_entries[0]               {'me_key': 'one', 'me_value': 1}
  *ma_keys->dk_entries[1]                                         None
  *ma_keys->dk_entries[2]                 {'me_key': 1, 'me_value': 1}
  INFO: ma_keys->dk_indices[1]                                       2
  INFO: ma_keys->dk_indices[2]                                   DUMMY
  INFO: ma_keys->dk_indices[3]                                   EMPTY
  INFO: ma_keys->dk_indices[4]                                   EMPTY
  INFO: ma_keys->dk_indices[5]                                       0
  INFO: ma_keys->dk_indices[6]                                   EMPTY
  INFO: ma_keys->dk_indices[7]                                   EMPTY
  ma_keys->dk_entries[0]                {'hash': -7679227854262793875, 'me_key': 133727775768768, 'me_value': 11370096}
  ma_keys->dk_entries[1]                                          None
  ma_keys->dk_entries[2]                {'hash': 1, 'me_key': 11370096, 'me_value': 11370096}
  ma_keys->dk_indices[1]                                             2
  ma_keys->dk_indices[2]                                            -2
  ma_keys->dk_indices[3]                                            -1
  ma_keys->dk_indices[4]                                            -1
  ma_keys->dk_indices[5]                                             0
  ma_keys->dk_indices[6]                                            -1
  ma_keys->dk_indices[7]                                            -1

```
<!-- docsub: end #code -->


<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md)
- [README](../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
