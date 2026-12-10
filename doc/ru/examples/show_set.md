[English](../../en/examples/show_set.md) | [Русский](show_set.md)

# Примеры с множествами

## Set

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_set/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show(set("cat"))
```
<!-- docsub: end #code -->

Вывод:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_set/0_out_py314.tmpl -->
```
type: set
ptr: 0x7cbc9290d9a0
repr: {'a', 'c', 't'}

+---------------------------------------------------------------------------------------------------------+
|                                           PySetObject *object                                           |
+------------+------------+----------------+--------------------------------------------------------------+
| type       | field      | value          | comment                                                      |
+------------+------------+----------------+--------------------------------------------------------------+
| Py_ssize_t | fill       | 3              | Number of filled slots (active + dummy).                     |
|            |            |                | Resize is triggered when fill > mask/2.                      |
| Py_ssize_t | used       | 3              | Number of active entries (len of the set).                   |
| Py_ssize_t | mask       | 0x7            | Mask for table index: idx = hash & mask.                     |
| Py_hash_t  | hash       | -0x1           | Cached hash of the frozenset (-1 if not yet computed).       |
|            |            |                | For a regular set this field is not used.                    |
| Py_ssize_t | finger     | 0              | Search finger: starting index for the next lookup.           |
| setentry * | table      | 0x7cbc9290d9e0 | Hash table with mask+1 entries. Entries are setentry         |
|            |            |                | {key, hash}. key == NULL means empty slot,                   |
|            |            |                | key == _PySet_Dummy means deleted slot.                      |
| setentry[] | smalltable | 0x7cbc9290d9e0 | The table points to a fixed-size smalltable for small tables |
|            |            |                | or to additional malloc'ed memory for bigger tables.         |
|            |            |                | The table pointer is never NULL which saves us from repeated |
|            |            |                | runtime null-tests.                                          |
+------------+------------+----------------+--------------------------------------------------------------+

+-------------------------------------------+
|            setentry *smalltable           |
+---+---------------------+----------+------+
| n | hash                | key      | *key |
+---+---------------------+----------+------+
| 0 | 0x0                 | NULL     |      |
| 1 | -0x204c3d7c98c411e7 | 0xae82f0 | a    |
| 2 | -0x7724317953eefbbe | 0xae8350 | c    |
| 3 | 0x0                 | NULL     |      |
| 4 | 0x0                 | NULL     |      |
| 5 | 0x0                 | NULL     |      |
| 6 | 0x656de4e4c12bca36  | 0xae8680 | t    |
| 7 | 0x0                 | NULL     |      |
+---+---------------------+----------+------+

```
<!-- docsub: end #code -->

## Frozenset

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_frozenset/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show(frozenset("cat"))
```
<!-- docsub: end #code -->

Вывод:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_frozenset/0_out_py314.tmpl -->
```
type: frozenset
ptr: 0x7708e9e119a0
repr: frozenset({'a', 't', 'c'})

+---------------------------------------------------------------------------------------------------------+
|                                           PySetObject *object                                           |
+------------+------------+----------------+--------------------------------------------------------------+
| type       | field      | value          | comment                                                      |
+------------+------------+----------------+--------------------------------------------------------------+
| Py_ssize_t | fill       | 3              | Number of filled slots (active + dummy).                     |
|            |            |                | Resize is triggered when fill > mask/2.                      |
| Py_ssize_t | used       | 3              | Number of active entries (len of the set).                   |
| Py_ssize_t | mask       | 0x7            | Mask for table index: idx = hash & mask.                     |
| Py_hash_t  | hash       | -0x1           | Cached hash of the frozenset (-1 if not yet computed).       |
|            |            |                | For a regular set this field is not used.                    |
| Py_ssize_t | finger     | 0              | Search finger: starting index for the next lookup.           |
| setentry * | table      | 0x7708e9e119e0 | Hash table with mask+1 entries. Entries are setentry         |
|            |            |                | {key, hash}. key == NULL means empty slot,                   |
|            |            |                | key == _PySet_Dummy means deleted slot.                      |
| setentry[] | smalltable | 0x7708e9e119e0 | The table points to a fixed-size smalltable for small tables |
|            |            |                | or to additional malloc'ed memory for bigger tables.         |
|            |            |                | The table pointer is never NULL which saves us from repeated |
|            |            |                | runtime null-tests.                                          |
+------------+------------+----------------+--------------------------------------------------------------+

+-------------------------------------------+
|            setentry *smalltable           |
+---+---------------------+----------+------+
| n | hash                | key      | *key |
+---+---------------------+----------+------+
| 0 | 0x0                 | NULL     |      |
| 1 | -0x222688a342f337b7 | 0xae82f0 | a    |
| 2 | 0x33a81ccfbdfd95ca  | 0xae8680 | t    |
| 3 | 0x0                 | NULL     |      |
| 4 | 0x0                 | NULL     |      |
| 5 | 0x0                 | NULL     |      |
| 6 | 0x0                 | NULL     |      |
| 7 | -0x41510d2ac3ead579 | 0xae8350 | c    |
+---+---------------------+----------+------+

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples.tmpl -->
## See also

- [Index](../index.md) — documentation index.
- [README](../../../README.md) — project overview.
<!-- docsub: end -->
