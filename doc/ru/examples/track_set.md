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
From: {'c', 'b', 'a'}
To:   {'c', 'b', 'd', 'a'}

Values changed:
  _info_values_smalltable[4]                             NULL => d
  _info_values_table[4]                                  NULL => d
  fill                                                      3 => 4
  smalltable[4].hash                                      0x0 => 0x8f13d82d54a92724
  smalltable[4].key                                      NULL => 11436928
  table[4].hash                                           0x0 => 0x8f13d82d54a92724
  table[4].key                                           NULL => 11436928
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
ptr: 0x7c11334119a0
repr: {'c', 'b', 'd', 'a'}

+-------------------------------------------------------------------------------------+
|                                 PySetObject *object                                 |
+------------+------------+----------------+------------------------------------------+
| type       | field      | value          | comment                                  |
+------------+------------+----------------+------------------------------------------+
| Py_ssize_t | fill       | 4              | Number of filled slots (active + dummy). |
|            |            |                | Resize is triggered when fill > mask/2.  |
| Py_ssize_t | used       | 4              | Number of active entries (len of the     |
|            |            |                | set).                                    |
| Py_ssize_t | mask       | 0x7            | Mask for table index: idx = hash & mask. |
| Py_hash_t  | hash       | -0x1           | Cached hash of the frozenset (-1 if not  |
|            |            |                | yet computed). For a regular set this    |
|            |            |                | field is not used.                       |
| Py_ssize_t | finger     | 0              | Search finger: starting index for the    |
|            |            |                | next lookup.                             |
| setentry * | table      | 0x7c11334119e0 | Hash table with mask+1 entries. Entries  |
|            |            |                | are setentry {key, hash}. key == NULL    |
|            |            |                | means empty slot, key == _PySet_Dummy    |
|            |            |                | means deleted slot.                      |
| setentry[] | smalltable | 0x7c11334119e0 | The table points to a fixed-size         |
|            |            |                | smalltable for small tables or to        |
|            |            |                | additional malloc'ed memory for bigger   |
|            |            |                | tables. The table pointer is never NULL  |
|            |            |                | which saves us from repeated runtime     |
|            |            |                | null-tests.                              |
+------------+------------+----------------+------------------------------------------+

     +--------------------------------+
     |      setentry *smalltable      |
+---++---------------------+----------++------+
| n || hash                | key      || *key |
+---++---------------------+----------++------+
| 0 || 0x45f49556c34a400   | 0xae8350 ||  c   |
| 1 || 0x0                 | NULL     ||      |
| 2 || 0x2b818b0baac51c22  | 0xae8320 ||  b   |
| 3 || 0x0                 | NULL     ||      |
| 4 || -0x70ec27d2ab56d8dc | 0xae8380 ||  d   |
| 5 || 0x0                 | NULL     ||      |
| 6 || -0x5c2bb1f09681ec62 | 0xae82f0 ||  a   |
| 7 || 0x0                 | NULL     ||      |
+---++---------------------+----------++------+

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
From: {'c', 'b', 'd', 'a'}
To:   {'b', 'd', 'a'}

Values changed:
  _info_values_smalltable[0]                                c => NULL
  _info_values_table[0]                                     c => NULL
  finger                                                    0 => 1
  smalltable[0].hash                        0x45f49556c34a400 => 0xffffffffffffffff
  smalltable[0].key                                  11436880 => NULL
  table[0].hash                             0x45f49556c34a400 => 0xffffffffffffffff
  table[0].key                                       11436880 => NULL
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
From: {'b', 'd', 'a'}
To:   set()

Values changed:
  _info_values_smalltable[2]                                b => NULL
  _info_values_smalltable[4]                                d => NULL
  _info_values_smalltable[6]                                a => NULL
  _info_values_table[2]                                     b => NULL
  _info_values_table[4]                                     d => NULL
  _info_values_table[6]                                     a => NULL
  fill                                                      4 => 0
  smalltable[0].hash                       0xffffffffffffffff => 0x0
  smalltable[2].hash                       0x2b818b0baac51c22 => 0x0
  smalltable[2].key                                  11436832 => NULL
  smalltable[4].hash                       0x8f13d82d54a92724 => 0x0
  smalltable[4].key                                  11436928 => NULL
  smalltable[6].hash                       0xa3d44e0f697e139e => 0x0
  smalltable[6].key                                  11436784 => NULL
  table[0].hash                            0xffffffffffffffff => 0x0
  table[2].hash                            0x2b818b0baac51c22 => 0x0
  table[2].key                                       11436832 => NULL
  table[4].hash                            0x8f13d82d54a92724 => 0x0
  table[4].key                                       11436928 => NULL
  table[6].hash                            0xa3d44e0f697e139e => 0x0
  table[6].key                                       11436784 => NULL
  used                                                      3 => 0

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md)
- [README](../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
