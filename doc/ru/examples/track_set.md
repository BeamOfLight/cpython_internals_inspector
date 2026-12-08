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
  fill                                              3 => 4
  used                                              3 => 4
  table[6].hash                                   0x0 => 0xd947b3f164736a47
  smalltable[6].hash                              0x0 => 0xd947b3f164736a47
  repr                                {'c', 'b', 'a'} => {'c', 'b', 'd', 'a'}
  table[6].key_ptr                               NULL => 0xae8380
  table[6].key                                   NULL => d
  smalltable[6].key_ptr                          NULL => 0xae8380
  smalltable[6].key                              NULL => d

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
ptr: 0x72c498011b60
repr: {'c', 'b', 'd', 'a'}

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
| setentry * | table      | 0x72c498011ba0     | Hash table with mask+1 entries. Entries are setentry         |
|            |            |                    | {key, hash}. key == NULL means empty slot,                   |
|            |            |                    | key == _PySet_Dummy means deleted slot.                      |
| setentry[] | smalltable | 0x72c498011ba0     | The table points to a fixed-size smalltable for small tables |
|            |            |                    | or to additional malloc'ed memory for bigger tables.         |
|            |            |                    | The table pointer is never NULL which saves us from repeated |
|            |            |                    | runtime null-tests.                                          |
+------------+------------+--------------------+--------------------------------------------------------------+

+-------------------------------------------------+
|               setentry *smalltable              |
+---+--------------------+----------+-------------+
| n | hash               | key_ptr  | comment_key |
+---+--------------------+----------+-------------+
| 0 | 0x0                | NULL     |             |
| 1 | 0xa765c209fca8ba31 | 0xae8350 | c           |
| 2 | 0x21ad9169e973c4d7 | 0xae8320 | b           |
| 3 | 0x0                | NULL     |             |
| 4 | 0x0                | NULL     |             |
| 5 | 0x0                | NULL     |             |
| 6 | 0xd947b3f164736a47 | 0xae8380 | d           |
| 7 | 0x1f7a9f0d703f495f | 0xae82f0 | a           |
+---+--------------------+----------+-------------+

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
  used                                              4 => 3
  finger                                            0 => 2
  table[1].hash                    0xa765c209fca8ba31 => 0xffffffffffffffff
  smalltable[1].hash               0xa765c209fca8ba31 => 0xffffffffffffffff
  repr                           {'c', 'b', 'd', 'a'} => {'b', 'd', 'a'}
  table[1].key_ptr                           0xae8350 => NULL
  table[1].key                                      c => NULL
  smalltable[1].key_ptr                      0xae8350 => NULL
  smalltable[1].key                                 c => NULL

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
  fill                                              4 => 0
  used                                              3 => 0
  table[1].hash                    0xffffffffffffffff => 0x0
  table[2].hash                    0x21ad9169e973c4d7 => 0x0
  table[6].hash                    0xd947b3f164736a47 => 0x0
  table[7].hash                    0x1f7a9f0d703f495f => 0x0
  smalltable[1].hash               0xffffffffffffffff => 0x0
  smalltable[2].hash               0x21ad9169e973c4d7 => 0x0
  smalltable[6].hash               0xd947b3f164736a47 => 0x0
  smalltable[7].hash               0x1f7a9f0d703f495f => 0x0
  repr                                {'b', 'd', 'a'} => set()
  table[2].key_ptr                           0xae8320 => NULL
  table[2].key                                      b => NULL
  table[6].key_ptr                           0xae8380 => NULL
  table[6].key                                      d => NULL
  table[7].key_ptr                           0xae82f0 => NULL
  table[7].key                                      a => NULL
  smalltable[2].key_ptr                      0xae8320 => NULL
  smalltable[2].key                                 b => NULL
  smalltable[6].key_ptr                      0xae8380 => NULL
  smalltable[6].key                                 d => NULL
  smalltable[7].key_ptr                      0xae82f0 => NULL
  smalltable[7].key                                 a => NULL

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md)
- [README](../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
