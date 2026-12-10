[English](../../en/examples/track_set.md) | [Русский](track_set.md)

# Примеры с трекером для множеств - SetTracker

## 1. Начало

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

s = cii.SetTracker(set("abc"))
s.add("d")
```
<!-- docsub: end #code -->

Вывод:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/0_out_py314.tmpl -->
```
From: {'b', 'c', 'a'}
To:   {'b', 'd', 'c', 'a'}

Values changed:
  _info_values_smalltable[2]                             NULL => d
  _info_values_table[2]                                  NULL => d
  fill                                                      3 => 4
  smalltable[2].hash                                      0x0 => 0xce6e05fbea058632
  smalltable[2].key                                      NULL => 11436928
  table[2].hash                                           0x0 => 0xce6e05fbea058632
  table[2].key                                           NULL => 11436928
  used                                                      3 => 4

```
<!-- docsub: end #code -->

## 2. Отображаем структуру

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/1_code_py314.tmpl -->
```python
s.show()
```
<!-- docsub: end #code -->

Вывод:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/1_out_py314.tmpl -->
```
type: set
ptr: 0x7140cff0d9a0
repr: {'b', 'd', 'c', 'a'}

+---------------------------------------------------------------------------------------------------------+
|                                           PySetObject *object                                           |
+------------+------------+----------------+--------------------------------------------------------------+
| type       | field      | value          | comment                                                      |
+------------+------------+----------------+--------------------------------------------------------------+
| Py_ssize_t | fill       | 4              | Number of filled slots (active + dummy).                     |
|            |            |                | Resize is triggered when fill > mask/2.                      |
| Py_ssize_t | used       | 4              | Number of active entries (len of the set).                   |
| Py_ssize_t | mask       | 0x7            | Mask for table index: idx = hash & mask.                     |
| Py_hash_t  | hash       | -0x1           | Cached hash of the frozenset (-1 if not yet computed).       |
|            |            |                | For a regular set this field is not used.                    |
| Py_ssize_t | finger     | 0              | Search finger: starting index for the next lookup.           |
| setentry * | table      | 0x7140cff0d9e0 | Hash table with mask+1 entries. Entries are setentry         |
|            |            |                | {key, hash}. key == NULL means empty slot,                   |
|            |            |                | key == _PySet_Dummy means deleted slot.                      |
| setentry[] | smalltable | 0x7140cff0d9e0 | The table points to a fixed-size smalltable for small tables |
|            |            |                | or to additional malloc'ed memory for bigger tables.         |
|            |            |                | The table pointer is never NULL which saves us from repeated |
|            |            |                | runtime null-tests.                                          |
+------------+------------+----------------+--------------------------------------------------------------+

+-------------------------------------------+
|            setentry *smalltable           |
+---+---------------------+----------+------+
| n | hash                | key      | *key |
+---+---------------------+----------+------+
| 0 | 0x674ee4f79ce48e30  | 0xae8320 | b    |
| 1 | 0x0                 | NULL     |      |
| 2 | -0x3191fa0415fa79ce | 0xae8380 | d    |
| 3 | 0x0                 | NULL     |      |
| 4 | 0x0                 | NULL     |      |
| 5 | 0x0                 | NULL     |      |
| 6 | -0x1d13e18bb6d5ce52 | 0xae8350 | c    |
| 7 | -0x738f1787a0127371 | 0xae82f0 | a    |
+---+---------------------+----------+------+

```
<!-- docsub: end #code -->

## 3. Извлекаем элемент

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/2_code_py314.tmpl -->
```python
s.pop()
```
<!-- docsub: end #code -->

Вывод:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/2_out_py314.tmpl -->
```
From: {'b', 'd', 'c', 'a'}
To:   {'d', 'c', 'a'}

Values changed:
  _info_values_smalltable[0]                                b => NULL
  _info_values_table[0]                                     b => NULL
  finger                                                    0 => 1
  smalltable[0].hash                       0x674ee4f79ce48e30 => 0xffffffffffffffff
  smalltable[0].key                                  11436832 => NULL
  table[0].hash                            0x674ee4f79ce48e30 => 0xffffffffffffffff
  table[0].key                                       11436832 => NULL
  used                                                      4 => 3

```
<!-- docsub: end #code -->

## 4. Очищаем множество

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/3_code_py314.tmpl -->
```python
s.clear()
```
<!-- docsub: end #code -->

Вывод:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/3_out_py314.tmpl -->
```
From: {'d', 'c', 'a'}
To:   set()

Values changed:
  _info_values_smalltable[2]                                d => NULL
  _info_values_smalltable[6]                                c => NULL
  _info_values_smalltable[7]                                a => NULL
  _info_values_table[2]                                     d => NULL
  _info_values_table[6]                                     c => NULL
  _info_values_table[7]                                     a => NULL
  fill                                                      4 => 0
  smalltable[0].hash                       0xffffffffffffffff => 0x0
  smalltable[2].hash                       0xce6e05fbea058632 => 0x0
  smalltable[2].key                                  11436928 => NULL
  smalltable[6].hash                       0xe2ec1e74492a31ae => 0x0
  smalltable[6].key                                  11436880 => NULL
  smalltable[7].hash                       0x8c70e8785fed8c8f => 0x0
  smalltable[7].key                                  11436784 => NULL
  table[0].hash                            0xffffffffffffffff => 0x0
  table[2].hash                            0xce6e05fbea058632 => 0x0
  table[2].key                                       11436928 => NULL
  table[6].hash                            0xe2ec1e74492a31ae => 0x0
  table[6].key                                       11436880 => NULL
  table[7].hash                            0x8c70e8785fed8c8f => 0x0
  table[7].key                                       11436784 => NULL
  used                                                      3 => 0

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md)
- [README](../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
