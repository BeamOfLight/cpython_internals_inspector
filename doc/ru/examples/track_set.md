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
From: {'a', 'c', 'b'}
To:   {'d', 'a', 'c', 'b'}

Values changed:
  _info_values_smalltable[2]                             NULL => d
  _info_values_table[2]                                  NULL => d
  fill                                                      3 => 4
  smalltable[2].hash                                      0x0 => 0x9f43831729b007a2
  smalltable[2].key                                      NULL => 11436928
  table[2].hash                                           0x0 => 0x9f43831729b007a2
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
ptr: 0x75a940478900
repr: {'d', 'a', 'c', 'b'}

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
| setentry * | table      | 0x75a940478940     | Hash table with mask+1 entries. Entries are setentry         |
|            |            |                    | {key, hash}. key == NULL means empty slot,                   |
|            |            |                    | key == _PySet_Dummy means deleted slot.                      |
| setentry[] | smalltable | 0x75a940478940     | The table points to a fixed-size smalltable for small tables |
|            |            |                    | or to additional malloc'ed memory for bigger tables.         |
|            |            |                    | The table pointer is never NULL which saves us from repeated |
|            |            |                    | runtime null-tests.                                          |
+------------+------------+--------------------+--------------------------------------------------------------+

+------------------------------------------+
|           setentry *smalltable           |
+---+--------------------+----------+------+
| n | hash               | key      | *key |
+---+--------------------+----------+------+
| 0 | 0x0                | NULL     |      |
| 1 | 0x0                | NULL     |      |
| 2 | 0x9f43831729b007a2 | 0xae8380 | d    |
| 3 | 0x7bd32abd3ec4b163 | 0xae82f0 | a    |
| 4 | 0x0                | NULL     |      |
| 5 | 0xc9eac15834450927 | 0xae8350 | c    |
| 6 | 0x0                | NULL     |      |
| 7 | 0xde88296b6b099ceb | 0xae8320 | b    |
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
From: {'d', 'a', 'c', 'b'}
To:   {'a', 'c', 'b'}

Values changed:
  _info_values_smalltable[2]                                d => NULL
  _info_values_table[2]                                     d => NULL
  finger                                                    0 => 3
  smalltable[2].hash                       0x9f43831729b007a2 => 0xffffffffffffffff
  smalltable[2].key                                  11436928 => NULL
  table[2].hash                            0x9f43831729b007a2 => 0xffffffffffffffff
  table[2].key                                       11436928 => NULL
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
From: {'a', 'c', 'b'}
To:   set()

Values changed:
  _info_values_smalltable[3]                                a => NULL
  _info_values_smalltable[5]                                c => NULL
  _info_values_smalltable[7]                                b => NULL
  _info_values_table[3]                                     a => NULL
  _info_values_table[5]                                     c => NULL
  _info_values_table[7]                                     b => NULL
  fill                                                      4 => 0
  smalltable[2].hash                       0xffffffffffffffff => 0x0
  smalltable[3].hash                       0x7bd32abd3ec4b163 => 0x0
  smalltable[3].key                                  11436784 => NULL
  smalltable[5].hash                       0xc9eac15834450927 => 0x0
  smalltable[5].key                                  11436880 => NULL
  smalltable[7].hash                       0xde88296b6b099ceb => 0x0
  smalltable[7].key                                  11436832 => NULL
  table[2].hash                            0xffffffffffffffff => 0x0
  table[3].hash                            0x7bd32abd3ec4b163 => 0x0
  table[3].key                                       11436784 => NULL
  table[5].hash                            0xc9eac15834450927 => 0x0
  table[5].key                                       11436880 => NULL
  table[7].hash                            0xde88296b6b099ceb => 0x0
  table[7].key                                       11436832 => NULL
  used                                                      3 => 0

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md)
- [README](../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
