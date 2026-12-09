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
Values changed:
  fill                                                        3 => 4
  used                                                        3 => 4
  table[6].hash                                             0x0 => 0x5e300d579cfdfaa6
  smalltable[6].hash                                        0x0 => 0x5e300d579cfdfaa6
  _info_repr                                    {'a', 'c', 'b'} => {'a', 'c', 'b', 'd'}
  table[6].key                                             NULL => 11436928
  _info_values_table[6]                                    NULL => d
  smalltable[6].key                                        NULL => 11436928
  _info_values_smalltable[6]                               NULL => d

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
ptr: 0x731cb7b0d9a0
repr: {'a', 'c', 'b', 'd'}

+-------------------------------------------------------------------------------------------------------------+
|                                             PySetObject *object                                             |
+------------+------------+--------------------+--------------------------------------------------------------+
| type       | field      | value              | comment                                                      |
+------------+------------+--------------------+--------------------------------------------------------------+
| Py_ssize_t | fill       | 4                  | Number of filled slots (active + dummy).                     |
|            |            |                    | Resize is triggered when fill > mask/2.                      |
| Py_ssize_t | used       | 4                  | Number of active entries (len of the set).                   |
| Py_ssize_t | mask       | 0x7                | Mask for table index: idx = hash & mask.                     |
| Py_hash_t  | hash       | 0xffffffffffffffff | Cached hash of the frozenset (-1 if not yet computed).       |
|            |            |                    | For a regular set this field is not used.                    |
| Py_ssize_t | finger     | 0                  | Search finger: starting index for the next lookup.           |
| setentry * | table      | 0x731cb7b0d9e0     | Hash table with mask+1 entries. Entries are setentry         |
|            |            |                    | {key, hash}. key == NULL means empty slot,                   |
|            |            |                    | key == _PySet_Dummy means deleted slot.                      |
| setentry[] | smalltable | 0x731cb7b0d9e0     | The table points to a fixed-size smalltable for small tables |
|            |            |                    | or to additional malloc'ed memory for bigger tables.         |
|            |            |                    | The table pointer is never NULL which saves us from repeated |
|            |            |                    | runtime null-tests.                                          |
+------------+------------+--------------------+--------------------------------------------------------------+

+------------------------------------------+
|           setentry *smalltable           |
+---+--------------------+----------+------+
| n | hash               | key      | *key |
+---+--------------------+----------+------+
| 0 | 0xcefcbc136a3059b8 | 0xae82f0 | a    |
| 1 | 0x0                | NULL     |      |
| 2 | 0x0                | NULL     |      |
| 3 | 0xac001ec43ed84d13 | 0xae8350 | c    |
| 4 | 0x71f068c87d2874   | 0xae8320 | b    |
| 5 | 0x0                | NULL     |      |
| 6 | 0x5e300d579cfdfaa6 | 0xae8380 | d    |
| 7 | 0x0                | NULL     |      |
+---+--------------------+----------+------+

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
Values changed:
  used                                                        4 => 3
  finger                                                      0 => 1
  table[0].hash                                 0xcefcbc136a3059b8 => 0xffffffffffffffff
  smalltable[0].hash                            0xcefcbc136a3059b8 => 0xffffffffffffffff
  _info_repr                                    {'a', 'c', 'b', 'd'} => {'c', 'b', 'd'}
  table[0].key                                         11436784 => NULL
  _info_values_table[0]                                       a => NULL
  smalltable[0].key                                    11436784 => NULL
  _info_values_smalltable[0]                                  a => NULL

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
Values changed:
  fill                                                        4 => 0
  used                                                        3 => 0
  table[0].hash                                 0xffffffffffffffff => 0x0
  table[3].hash                                 0xac001ec43ed84d13 => 0x0
  table[4].hash                                 0x71f068c87d2874 => 0x0
  table[6].hash                                 0x5e300d579cfdfaa6 => 0x0
  smalltable[0].hash                            0xffffffffffffffff => 0x0
  smalltable[3].hash                            0xac001ec43ed84d13 => 0x0
  smalltable[4].hash                            0x71f068c87d2874 => 0x0
  smalltable[6].hash                            0x5e300d579cfdfaa6 => 0x0
  _info_repr                                    {'c', 'b', 'd'} => set()
  table[3].key                                         11436880 => NULL
  table[4].key                                         11436832 => NULL
  table[6].key                                         11436928 => NULL
  _info_values_table[3]                                       c => NULL
  _info_values_table[4]                                       b => NULL
  _info_values_table[6]                                       d => NULL
  smalltable[3].key                                    11436880 => NULL
  smalltable[4].key                                    11436832 => NULL
  smalltable[6].key                                    11436928 => NULL
  _info_values_smalltable[3]                                  c => NULL
  _info_values_smalltable[4]                                  b => NULL
  _info_values_smalltable[6]                                  d => NULL

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md)
- [README](../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
