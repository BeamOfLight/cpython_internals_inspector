[English](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/en/examples/track_dict.md) | [Русский](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/examples/track_dict.md)

# Примеры с трекером для словарей - DictTracker

## 1. Начало

```python
import cpython_internals_inspector as cii

d = cii.DictTracker(dict(one=1))
d["tmp"]=2
```

Вывод:
```
Values changed:
  ma_used                                           1 => 2
  ma_keys.dk_usable                                 4 => 3
  ma_keys.dk_nentries                               1 => 2
  ma_keys.dk_indices[0]                            -1 => 1
Iterable item added:
  ma_keys.dk_entries[1]          {'me_key': 133255315755088, 'me_value': 11370128, 'key': 'tmp', 'value': 2}
```

## 2. Добавляем элемент
```python
d[1] = 1
```

Вывод:
```
Values changed:
  ma_used                                           2 => 3
  ma_keys_ptr                          0x7931eb012f30 => 0x7931eafa1890
  ma_keys.dk_kind                                   1 => 0
  ma_keys.dk_usable                                 3 => 2
  ma_keys.dk_nentries                               2 => 3
  ma_keys.dk_indices_ptr               0x7931eb012f50 => 0x7931eafa18b0
  ma_keys.dk_indices[1]                            -1 => 2
  ma_keys.dk_entries_elem_type     PyDictUnicodeEntry => PyDictKeyEntry
  ma_keys.dk_entries_elem_size                     16 => 24
Iterable item added:
  ma_keys.dk_entries[2]          {'hash': 1, 'me_key': 11370096, 'me_value': 11370096, 'key': 1, 'value': 1}
Dictionary item added:
  ma_keys.dk_entries[0].hash
  ma_keys.dk_entries[1].hash
```

## 3. Отображаем структуру
```python
d.show()
```

Вывод:
```
cpython_internals_inspector(dict): {'one': 1, 'tmp': 2, 1: 1}

+-----------------------------------------------------------------------------------------------------------+
|                                            PyDictObject *object                                           |
+--------------------+-----------+----------------+---------------------------------------------------------+
| type               | field     | value          | comment                                                 |
+--------------------+-----------+----------------+---------------------------------------------------------+
| Py_ssize_t         | ma_used   | 3              | Number of items in the dictionary.                      |
| PyDictKeysObject * | ma_keys   | 0x7931eaedeb50 | Shared keys/indices/entries table.                      |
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
| char[]     | dk_indices          | 0x7931eaedeb70 | Actual hash table of dk_size entries. It holds indices             |
|            |                     |                | in dk_entries, or DKIX_EMPTY(-1) or DKIX_DUMMY(-2)                 |
|            |                     |                | PyDictKeyEntry or PyDictUnicodeEntry dk_entries[] array follows    |
+------------+---------------------+----------------+--------------------------------------------------------------------+

+---------------------+
| int8_t[] dk_indices |
+-------+-------------+
| n_0   | slot_0      |
+-------+-------------+
| 0     | 1           |
| 1     | 2           |
| 2     | 0           |
| 3     | EMPTY       |
| 4     | EMPTY       |
| 5     | EMPTY       |
| 6     | EMPTY       |
| 7     | EMPTY       |
+-------+-------------+

+----------------------------------------------------------------------------------+
|                           PyDictKeyEntry[] dk_entries                            |
+---+--------------------+----------------+----------+-------------+---------------+
| n |        hash        |     me_key     | me_value | comment_key | comment_value |
+---+--------------------+----------------+----------+-------------+---------------+
| 0 | 0x2b1c02db3e7d12ea | 0x7931ebf3e9d0 | 0xad7e70 |     one     |       1       |
| 1 | 0x48aa5b80d643ad60 | 0x7931ebc29050 | 0xad7e90 |     tmp     |       2       |
| 2 |        0x1         |    0xad7e70    | 0xad7e70 |      1      |       1       |
+---+--------------------+----------------+----------+-------------+---------------+
```

## 4. Извлекаем элемент
```python
d.pop("tmp")
```

Вывод:
```
Values changed:
  ma_used                                           3 => 2
  ma_keys.dk_indices[0]                             1 => -2
  ma_keys.dk_entries[1]          {'hash': 5236098125680323936, 'me_key': 133255315755088, 'me_value': 11370128, 'key': 'tmp', 'value': 2} => NULL
2
```

## 5. Очищаем
```python
d.clear()
```

Вывод:
```
Values changed:
  ma_used                                           2 => 0
  ma_keys_ptr                          0x7931eafa1890 => 0xaab7c0
  ma_keys.dk_refcnt                                 1 => -9223372036854775808
  ma_keys.dk_log2_size                              3 => 0
  ma_keys.dk_kind                                   0 => 1
  ma_keys.dk_version                                0 => 1
  ma_keys.dk_usable                                 2 => 0
  ma_keys.dk_nentries                               3 => 0
  ma_keys.dk_indices_elem_type                 int8_t => int64_t
  ma_keys.dk_indices_elem_size                      1 => 8
  ma_keys.dk_indices_ptr               0x7931eafa18b0 => 0xaab7e0
  ma_keys.dk_entries_elem_type         PyDictKeyEntry => PyDictUnicodeEntry
  ma_keys.dk_entries_elem_size                     24 => 16
Iterable item removed:
  ma_keys.dk_indices[0]          -2
  ma_keys.dk_indices[1]          2
  ma_keys.dk_indices[2]          0
  ma_keys.dk_indices[4]          -1
  ma_keys.dk_indices[5]          -1
  ma_keys.dk_indices[6]          -1
  ma_keys.dk_indices[7]          -1
  ma_keys.dk_entries[0]          {'hash': 3106360983648277226, 'me_key': 133255318989264, 'me_value': 11370096, 'key': 'one', 'value': 1}
  ma_keys.dk_entries[1]          None
  ma_keys.dk_entries[2]          {'hash': 1, 'me_key': 11370096, 'me_value': 11370096, 'key': 1, 'value': 1}
```


## См. также

[README](../../README.ru.md) — обзор проекта.
[Репозиторий на GitHub.](https://github.com/BeamOfLight/cpython_internals_inspector)
