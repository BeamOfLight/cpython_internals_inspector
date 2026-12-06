[English](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/en/examples/track_set.md) | [Русский](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/examples/track_set.md)

# Примеры с трекером для множеств - SetTracker

## 1. Начало

```python
import cpython_internals_inspector as cii

s = cii.SetTracker(set('abc'))
s.add('d')
```

Вывод:
```
Values changed:
  fill                                              3 => 4
  used                                              3 => 4
  table[3].hash                                   0x0 => 0x35688e4003bd69dc
  smalltable[3].hash                              0x0 => 0x35688e4003bd69dc
  table[3].key_ptr                               NULL => 0xae8380
  table[3].key                                   NULL => d
  smalltable[3].key_ptr                          NULL => 0xae8380
  smalltable[3].key                              NULL => d
```

## 2. Отображаем структуру
```python
s.show()
```

Вывод:
```
cpython_internals_inspector(set): {'c', 'b', 'd', 'a'}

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
| setentry * | table      | 0x7931eaee3960     | Hash table with mask+1 entries. Entries are setentry         |
|            |            |                    | {key, hash}. key == NULL means empty slot,                   |
|            |            |                    | key == _PySet_Dummy means deleted slot.                      |
| setentry[] | smalltable | 0x7931eaee3960     | The table points to a fixed-size smalltable for small tables |
|            |            |                    | or to additional malloc'ed memory for bigger tables.         |
|            |            |                    | The table pointer is never NULL which saves us from repeated |
|            |            |                    | runtime null-tests.                                          |
+------------+------------+--------------------+--------------------------------------------------------------+

+-------------------------------------------------+
|               setentry *smalltable              |
+---+--------------------+----------+-------------+
| n | hash               | key_ptr  | comment_key |
+---+--------------------+----------+-------------+
| 0 | 0x9c612f5843a26874 | 0xae8350 | c           |
| 1 | 0xcb643b66542ddaf9 | 0xae8320 | b           |
| 2 | 0x0                | NULL     |             |
| 3 | 0x35688e4003bd69dc | 0xae8380 | d           |
| 4 | 0x43823ecc98a8ae04 | 0xae82f0 | a           |
| 5 | 0x0                | NULL     |             |
| 6 | 0x0                | NULL     |             |
| 7 | 0x0                | NULL     |             |
+---+--------------------+----------+-------------+
```

## 3. Извлекаем элемент
```python
s.pop()
```

Вывод:
```
Values changed:
  used                                              4 => 3
  finger                                            0 => 1
  table[0].hash                    0x9c612f5843a26874 => 0xffffffffffffffff
  smalltable[0].hash               0x9c612f5843a26874 => 0xffffffffffffffff
  table[0].key_ptr                           0xae8350 => NULL
  table[0].key                                      c => NULL
  smalltable[0].key_ptr                      0xae8350 => NULL
  smalltable[0].key                                 c => NULL
'c'
```

## 4. Очищаем множество
```python
s.clear()
```

Вывод:
```
Values changed:
  fill                                              4 => 0
  used                                              3 => 0
  table[0].hash                    0xffffffffffffffff => 0x0
  table[1].hash                    0xcb643b66542ddaf9 => 0x0
  table[3].hash                    0x35688e4003bd69dc => 0x0
  table[4].hash                    0x43823ecc98a8ae04 => 0x0
  smalltable[0].hash               0xffffffffffffffff => 0x0
  smalltable[1].hash               0xcb643b66542ddaf9 => 0x0
  smalltable[3].hash               0x35688e4003bd69dc => 0x0
  smalltable[4].hash               0x43823ecc98a8ae04 => 0x0
  table[1].key_ptr                           0xae8320 => NULL
  table[1].key                                      b => NULL
  table[3].key_ptr                           0xae8380 => NULL
  table[3].key                                      d => NULL
  table[4].key_ptr                           0xae82f0 => NULL
  table[4].key                                      a => NULL
  smalltable[1].key_ptr                      0xae8320 => NULL
  smalltable[1].key                                 b => NULL
  smalltable[3].key_ptr                      0xae8380 => NULL
  smalltable[3].key                                 d => NULL
  smalltable[4].key_ptr                      0xae82f0 => NULL
  smalltable[4].key                                 a => NULL
```


## См. также

[README](../../README.ru.md) — обзор проекта.
[Репозиторий на GitHub.](https://github.com/BeamOfLight/cpython_internals_inspector)
