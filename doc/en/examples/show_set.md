[English](show_set.md) | [Русский](../../ru/examples/show_set.md)

# Set examples

A `set` and a `frozenset` share the same `PySetObject` layout. The
difference is the `hash` field: for `set` it is always `-1` (not used),
for `frozenset` it is the cached hash (or `-1` if not computed yet).

For the meaning of `_info_*` fields and the `||` separator in array
tables, see [Legend](../legend.md).

## Set

`cii.show(set("cat"))` — look at:

- `fill = 3`: three filled slots (active + dummy). No deletions yet, so
  `fill == used`.
- `used = 3`: three active entries (`len(set("cat")) == 3`).
- `mask = 0x7`: the table has `mask + 1 = 8` slots.
- `hash = -0x1`: a regular `set` does not use the cached hash field.
- `smalltable` has `PySet_MINSIZE = 8` rows; three of them have a key
  (`c`, `a`, `t`), the rest are `NULL`.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_set/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show(set("cat"))
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_set/0_out_py314.tmpl -->
```
type: set
ptr: 0x76e79e30d9a0
repr: {'c', 'a', 't'}

+-------------------------------------------------------------------------------------+
|                                 PySetObject *object                                 |
+------------+------------+----------------+------------------------------------------+
| type       | field      | value          | comment                                  |
+------------+------------+----------------+------------------------------------------+
| Py_ssize_t | fill       | 3              | Number of filled slots (active + dummy). |
|            |            |                | Resize is triggered when fill > mask/2.  |
| Py_ssize_t | used       | 3              | Number of active entries (len of the     |
|            |            |                | set).                                    |
| Py_ssize_t | mask       | 0x7            | Mask for table index: idx = hash & mask. |
| Py_hash_t  | hash       | -0x1           | Cached hash of the frozenset (-1 if not  |
|            |            |                | yet computed). For a regular set this    |
|            |            |                | field is not used.                       |
| Py_ssize_t | finger     | 0              | Search finger: starting index for the    |
|            |            |                | next lookup.                             |
| setentry * | table      | 0x76e79e30d9e0 | Hash table with mask+1 entries. Entries  |
|            |            |                | are setentry {key, hash}. key == NULL    |
|            |            |                | means empty slot, key == _PySet_Dummy    |
|            |            |                | means deleted slot.                      |
| setentry[] | smalltable | 0x76e79e30d9e0 | The table points to a fixed-size         |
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
| 0 || -0x5834b121d7319ae8 | 0xae8350 ||  c   |
| 1 || 0x3b6595b13a4fa669  | 0xae82f0 ||  a   |
| 2 || 0x0                 | NULL     ||      |
| 3 || 0x0                 | NULL     ||      |
| 4 || 0x0                 | NULL     ||      |
| 5 || 0x1aeebb5b3ec67665  | 0xae8680 ||  t   |
| 6 || 0x0                 | NULL     ||      |
| 7 || 0x0                 | NULL     ||      |
+---++---------------------+----------++------+

```
<!-- docsub: end #code -->

The `smalltable` rows show `hash` and `key` (address) plus `*key`
(dereferenced value). Rows with `key = NULL` are empty slots. The order
of `c`, `a`, `t` in the table is the order of their hash slots, not the
order of insertion — a `set` does not preserve insertion order.

## Frozenset

`cii.show(frozenset("cat"))` — look at:

- `hash = -0x1` if the hash was not computed yet. If you call
  `hash(frozenset("cat"))` before `cii.show`, the field will contain the
  cached hash.
- Everything else is the same as for `set`: `fill`, `used`, `mask`, and
  `smalltable` layout do not depend on mutability.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_frozenset/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show(frozenset("cat"))
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_frozenset/0_out_py314.tmpl -->
```
type: frozenset
ptr: 0x732f45e119a0
repr: frozenset({'c', 'a', 't'})

+-------------------------------------------------------------------------------------+
|                                 PySetObject *object                                 |
+------------+------------+----------------+------------------------------------------+
| type       | field      | value          | comment                                  |
+------------+------------+----------------+------------------------------------------+
| Py_ssize_t | fill       | 3              | Number of filled slots (active + dummy). |
|            |            |                | Resize is triggered when fill > mask/2.  |
| Py_ssize_t | used       | 3              | Number of active entries (len of the     |
|            |            |                | set).                                    |
| Py_ssize_t | mask       | 0x7            | Mask for table index: idx = hash & mask. |
| Py_hash_t  | hash       | -0x1           | Cached hash of the frozenset (-1 if not  |
|            |            |                | yet computed). For a regular set this    |
|            |            |                | field is not used.                       |
| Py_ssize_t | finger     | 0              | Search finger: starting index for the    |
|            |            |                | next lookup.                             |
| setentry * | table      | 0x732f45e119e0 | Hash table with mask+1 entries. Entries  |
|            |            |                | are setentry {key, hash}. key == NULL    |
|            |            |                | means empty slot, key == _PySet_Dummy    |
|            |            |                | means deleted slot.                      |
| setentry[] | smalltable | 0x732f45e119e0 | The table points to a fixed-size         |
|            |            |                | smalltable for small tables or to        |
|            |            |                | additional malloc'ed memory for bigger   |
|            |            |                | tables. The table pointer is never NULL  |
|            |            |                | which saves us from repeated runtime     |
|            |            |                | null-tests.                              |
+------------+------------+----------------+------------------------------------------+

     +-------------------------------+
     |      setentry *smalltable     |
+---++--------------------+----------++------+
| n || hash               | key      || *key |
+---++--------------------+----------++------+
| 0 || 0x7334a8310cdc8538 | 0xae8350 ||  c   |
| 1 || 0x1456bc6e1ffe6af1 | 0xae82f0 ||  a   |
| 2 || 0x0                | NULL     ||      |
| 3 || 0x0                | NULL     ||      |
| 4 || 0x1dc424a8b32590a4 | 0xae8680 ||  t   |
| 5 || 0x0                | NULL     ||      |
| 6 || 0x0                | NULL     ||      |
| 7 || 0x0                | NULL     ||      |
+---++--------------------+----------++------+

```
<!-- docsub: end #code -->

`frozenset` is immutable, so `fill` and `used` never change after
creation. The `hash` field may be `-1` (not computed) or a value (cached
after `hash()` is called). For a regular `set`, `hash` is always `-1`.

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples.tmpl -->
## See also

- [Index](../index.md) — documentation index.
- [Legend](../legend.md) — C types, column names, and `_info_*` metadata.
- [README](../../../README.md) — project overview.
<!-- docsub: end -->
