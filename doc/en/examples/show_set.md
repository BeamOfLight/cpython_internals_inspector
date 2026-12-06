[English](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/en/examples/show_set.md) | [Русский](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/examples/show_set.md)

# Set examples

## Set
```python
import cpython_internals_inspector as cii

cii.show(set("cat"))
```

Output:
```
cpython_internals_inspector(set): {'t', 'c', 'a'}

+-------------------------------------------------------------------------------------------------------------+
|                                             PySetObject *object                                             |
+------------+------------+--------------------+--------------------------------------------------------------+
| type       | field      | value              | comment                                                      |
+------------+------------+--------------------+--------------------------------------------------------------+
| Py_ssize_t | fill       | 3                  | Number of filled slots (active + dummy).                     |
|            |            |                    | Resize is triggered when fill > mask/2.                      |
| Py_ssize_t | used       | 3                  | Number of active entries (len of the set).                   |
| Py_ssize_t | mask       | 0x7                | Mask for table index: idx = hash & mask.                     |
| Py_hash_t  | hash       | 0xffffffffffffffff | Cached hash of the frozenset (-1 if not yet computed).       |
|            |            |                    | For a regular set this field is not used.                    |
| Py_ssize_t | finger     | 0                  | Search finger: starting index for the next lookup.           |
| setentry * | table      | 0x7bca9f52a460     | Hash table with mask+1 entries. Entries are setentry         |
|            |            |                    | {key, hash}. key == NULL means empty slot,                   |
|            |            |                    | key == _PySet_Dummy means deleted slot.                      |
| setentry[] | smalltable | 0x7bca9f52a460     | The table points to a fixed-size smalltable for small tables |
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
| 1 | 0x0                | NULL     |             |
| 2 | 0x2b9940655ba87e82 | 0xae8680 | t           |
| 3 | 0xd54246211a246813 | 0xae8350 | c           |
| 4 | 0x6ba06d08c0ab7424 | 0xae82f0 | a           |
| 5 | 0x0                | NULL     |             |
| 6 | 0x0                | NULL     |             |
| 7 | 0x0                | NULL     |             |
+---+--------------------+----------+-------------+
```

## Frozenset
```python
import cpython_internals_inspector as cii

cii.show(frozenset("cat"))
```

Output:
```
cpython_internals_inspector(frozenset): frozenset({'t', 'c', 'a'})

+-------------------------------------------------------------------------------------------------------------+
|                                             PySetObject *object                                             |
+------------+------------+--------------------+--------------------------------------------------------------+
| type       | field      | value              | comment                                                      |
+------------+------------+--------------------+--------------------------------------------------------------+
| Py_ssize_t | fill       | 3                  | Number of filled slots (active + dummy).                     |
|            |            |                    | Resize is triggered when fill > mask/2.                      |
| Py_ssize_t | used       | 3                  | Number of active entries (len of the set).                   |
| Py_ssize_t | mask       | 0x7                | Mask for table index: idx = hash & mask.                     |
| Py_hash_t  | hash       | 0xffffffffffffffff | Cached hash of the frozenset (-1 if not yet computed).       |
|            |            |                    | For a regular set this field is not used.                    |
| Py_ssize_t | finger     | 0                  | Search finger: starting index for the next lookup.           |
| setentry * | table      | 0x7bca9f52b420     | Hash table with mask+1 entries. Entries are setentry         |
|            |            |                    | {key, hash}. key == NULL means empty slot,                   |
|            |            |                    | key == _PySet_Dummy means deleted slot.                      |
| setentry[] | smalltable | 0x7bca9f52b420     | The table points to a fixed-size smalltable for small tables |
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
| 1 | 0x0                | NULL     |             |
| 2 | 0x2b9940655ba87e82 | 0xae8680 | t           |
| 3 | 0xd54246211a246813 | 0xae8350 | c           |
| 4 | 0x6ba06d08c0ab7424 | 0xae82f0 | a           |
| 5 | 0x0                | NULL     |             |
| 6 | 0x0                | NULL     |             |
| 7 | 0x0                | NULL     |             |
+---+--------------------+----------+-------------+
```

## See also

[Index](../index.md) — documentation index.
[README](../../../README.md) — project overview.
[GitHub repository.](https://github.com/BeamOfLight/cpython_internals_inspector)