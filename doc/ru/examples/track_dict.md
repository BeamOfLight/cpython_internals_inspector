[English](../../en/examples/track_dict.md) | [Русский](track_dict.md)

# Примеры с трекером для словарей - DictTracker

## 1. Начало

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
Values changed:
  ma_used                                                     1 => 2
  ma_keys.dk_usable                                           4 => 3
  ma_keys.dk_nentries                                         1 => 2
  ma_keys.dk_indices[2]                                      -1 => 1
  ma_keys._info_dk_indices[2]                             EMPTY => 1
  _info_repr                                         {'one': 1} => {'one': 1, 'tmp': 2}
Iterable item added:
  ma_keys.dk_entries[1]                         {'me_key': 137143094755616, 'me_value': 11370128}
  ma_keys._info_values_dk_entries[1]            {'me_key': 'tmp', 'me_value': 2}

```
<!-- docsub: end #code -->

## 2. Добавляем элемент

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
Values changed:
  ma_used                                                     2 => 3
  _info_ptr_ma_keys                              0x7cbb1c621630 => 0x7cbb1c678170
  ma_keys.dk_kind                                             1 => 0
  ma_keys.dk_usable                                           3 => 2
  ma_keys.dk_nentries                                         2 => 3
  ma_keys._info_dk_kind                                 UNICODE => GENERAL
  ma_keys._info_ptr_dk_indices                   0x7cbb1c621650 => 0x7cbb1c678190
  ma_keys.dk_indices[1]                                      -1 => 2
  ma_keys._info_dk_indices[1]                             EMPTY => 2
  ma_keys._info_dk_entries_elem_type            PyDictUnicodeEntry => PyDictKeyEntry
  ma_keys._info_dk_entries_elem_size                         16 => 24
  _info_repr                                    {'one': 1, 'tmp': 2} => {'one': 1, 'tmp': 2, 1: 1}
Iterable item added:
  ma_keys.dk_entries[2]                         {'hash': 1, 'me_key': 11370096, 'me_value': 11370096}
  ma_keys._info_values_dk_entries[2]            {'me_key': 1, 'me_value': 1}
Dictionary item added:
  ma_keys.dk_entries[0].hash
  ma_keys.dk_entries[1].hash

```
<!-- docsub: end #code -->

## 3. Отображаем структуру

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
ptr: 0x7cbb1d71e8c0
repr: {'one': 1, 'tmp': 2, 1: 1}

+-----------------------------------------------------------------------------------------------------------+
|                                            PyDictObject *object                                           |
+--------------------+-----------+----------------+---------------------------------------------------------+
| type               | field     | value          | comment                                                 |
+--------------------+-----------+----------------+---------------------------------------------------------+
| Py_ssize_t         | ma_used   | 3              | Number of items in the dictionary.                      |
| PyDictKeysObject * | ma_keys   | 0x7cbb1c678170 | Shared keys/indices/entries table.                      |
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
| uint8_t    | dk_kind             | 0              | Kind of keys: GENERAL                                              |
| uint32_t   | dk_version          | 0              | Version number. Reset to 0 by any modification to keys.            |
| Py_ssize_t | dk_usable           | 2              | Number of usable entries in dk_entries.                            |
| Py_ssize_t | dk_nentries         | 3              | Number of used entries in dk_entries.                              |
| char[]     | dk_indices          | 0x7cbb1c678190 | Actual hash table of dk_size entries. It holds indices             |
|            |                     |                | in dk_entries, or DKIX_EMPTY(-1) or DKIX_DUMMY(-2)                 |
|            |                     |                | PyDictKeyEntry or PyDictUnicodeEntry dk_entries[] array follows    |
+------------+---------------------+----------------+--------------------------------------------------------------------+

+---------------------+
| int8_t[] dk_indices |
+-------+-------------+
| n_0   | slot_0      |
+-------+-------------+
| 0     | 0           |
| 1     | 2           |
| 2     | 1           |
| 3     | EMPTY       |
| 4     | EMPTY       |
| 5     | EMPTY       |
| 6     | EMPTY       |
| 7     | EMPTY       |
+-------+-------------+

+--------------------------------------------------------------------------+
|                       PyDictKeyEntry[] dk_entries                        |
+---+--------------------+----------------+----------+---------+-----------+
| n |        hash        |     me_key     | me_value | *me_key | *me_value |
+---+--------------------+----------------+----------+---------+-----------+
| 0 | 0x78cd45cfcd41eba8 | 0x7cbb1d7240c0 | 0xad7e70 |   one   |     1     |
| 1 | 0x92593f848cc73628 | 0x7cbb1d724120 | 0xad7e90 |   tmp   |     2     |
| 2 |        0x1         |    0xad7e70    | 0xad7e70 |    1    |     1     |
+---+--------------------+----------------+----------+---------+-----------+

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
Values changed:
  ma_used                                                     3 => 2
  ma_keys.dk_indices[2]                                       1 => -2
  ma_keys._info_dk_indices[2]                                 1 => DUMMY
  _info_repr                                    {'one': 1, 'tmp': 2, 1: 1} => {'one': 1, 1: 1}
  ma_keys.dk_entries[1]                         {'hash': -7901214232714725848, 'me_key': 137143094755616, 'me_value': 11370128} => NULL
  ma_keys._info_values_dk_entries[1]            {'me_key': 'tmp', 'me_value': 2} => NULL

```
<!-- docsub: end #code -->

## 5. Очищаем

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
Values changed:
  ma_used                                                     2 => 0
  _info_ptr_ma_keys                              0x7cbb1c678170 => 0xaab7c0
  ma_keys.dk_refcnt                                           1 => -9223372036854775808
  ma_keys.dk_log2_size                                        3 => 0
  ma_keys.dk_kind                                             0 => 1
  ma_keys.dk_version                                          0 => 1
  ma_keys.dk_usable                                           2 => 0
  ma_keys.dk_nentries                                         3 => 0
  ma_keys._info_dk_kind                                 GENERAL => UNICODE
  ma_keys._info_dk_indices_elem_type                     int8_t => int64_t
  ma_keys._info_dk_indices_elem_size                          1 => 8
  ma_keys._info_ptr_dk_indices                   0x7cbb1c678190 => 0xaab7e0
  ma_keys._info_dk_entries_elem_type             PyDictKeyEntry => PyDictUnicodeEntry
  ma_keys._info_dk_entries_elem_size                         24 => 16
  _info_repr                                    {'one': 1, 1: 1} => {}
Iterable item removed:
  ma_keys.dk_indices[0]                         0
  ma_keys.dk_indices[1]                         2
  ma_keys.dk_indices[2]                         -2
  ma_keys.dk_indices[4]                         -1
  ma_keys.dk_indices[5]                         -1
  ma_keys.dk_indices[6]                         -1
  ma_keys.dk_indices[7]                         -1
  ma_keys._info_dk_indices[0]                   0
  ma_keys._info_dk_indices[1]                   2
  ma_keys._info_dk_indices[2]                   DUMMY
  ma_keys._info_dk_indices[4]                   EMPTY
  ma_keys._info_dk_indices[5]                   EMPTY
  ma_keys._info_dk_indices[6]                   EMPTY
  ma_keys._info_dk_indices[7]                   EMPTY
  ma_keys.dk_entries[0]                         {'hash': 8704690413581233064, 'me_key': 137143094755520, 'me_value': 11370096}
  ma_keys.dk_entries[1]                         None
  ma_keys.dk_entries[2]                         {'hash': 1, 'me_key': 11370096, 'me_value': 11370096}
  ma_keys._info_values_dk_entries[0]            {'me_key': 'one', 'me_value': 1}
  ma_keys._info_values_dk_entries[1]            None
  ma_keys._info_values_dk_entries[2]            {'me_key': 1, 'me_value': 1}

```
<!-- docsub: end #code -->


<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md)
- [README](../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
