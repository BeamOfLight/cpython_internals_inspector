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
ptr: 0x7c1c5270d9a0
repr: {'t', 'c', 'a'}
sys.getsizeof: 216

+------------------------------------------------------+
|                 PySetObject *object                  |
+-------------+----------------+------+----------------+
| field       | type           | size | value          |
+-------------+----------------+------+----------------+
| ob_refcnt   | Py_ssize_t     | 8    | 5              |
| ob_type     | PyTypeObject * | 8    | 0xa8b480       |
| gc_head     | PyGC_Head      | 16   | PyGC_Head      |
| fill        | Py_ssize_t     | 8    | 3              |
| used        | Py_ssize_t     | 8    | 3              |
| mask        | Py_ssize_t     | 8    | 0x7            |
| hash        | Py_hash_t      | 8    | -0x1           |
| finger      | Py_ssize_t     | 8    | 0              |
| table       | setentry *     | 8    | 0x7c1c5270d9e0 |
| smalltable  | setentry[]     | 128  | 0x7c1c5270d9e0 |
| weakreflist | PyObject *     | 8    | NULL           |
+-------------+----------------+------+----------------+
| table_bytes |                | 0    |                |
+-------------+----------------+------+----------------+
| total_size  |                | 216  |                |
+-------------+----------------+------+----------------+

+--------------------------------+
|            setentry            |
+------------+------------+------+
| field      | type       | size |
+------------+------------+------+
| hash       | Py_hash_t  | 8    |
| key        | PyObject * | 8    |
+------------+------------+------+
| total_size |            | 16   |
+------------+------------+------+

     +-------------------------------+
     |      setentry *smalltable     |
+---++--------------------+----------++------+
| n || hash               | key      || *key |
+---++--------------------+----------++------+
| 0 || 0x3fca82ca13e905a8 | 0xae8680 ||  t   |
| 1 || 0x6d0970da7642efa1 | 0xae8350 ||  c   |
| 2 || 0x0                | NULL     ||      |
| 3 || 0x5fac7f74866d2a7b | 0xae82f0 ||  a   |
| 4 || 0x0                | NULL     ||      |
| 5 || 0x0                | NULL     ||      |
| 6 || 0x0                | NULL     ||      |
| 7 || 0x0                | NULL     ||      |
+---++--------------------+----------++------+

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
ptr: 0x72d55020d9a0
repr: frozenset({'c', 't', 'a'})
sys.getsizeof: 216

+------------------------------------------------------+
|                 PySetObject *object                  |
+-------------+----------------+------+----------------+
| field       | type           | size | value          |
+-------------+----------------+------+----------------+
| ob_refcnt   | Py_ssize_t     | 8    | 5              |
| ob_type     | PyTypeObject * | 8    | 0xa8b940       |
| gc_head     | PyGC_Head      | 16   | PyGC_Head      |
| fill        | Py_ssize_t     | 8    | 3              |
| used        | Py_ssize_t     | 8    | 3              |
| mask        | Py_ssize_t     | 8    | 0x7            |
| hash        | Py_hash_t      | 8    | -0x1           |
| finger      | Py_ssize_t     | 8    | 0              |
| table       | setentry *     | 8    | 0x72d55020d9e0 |
| smalltable  | setentry[]     | 128  | 0x72d55020d9e0 |
| weakreflist | PyObject *     | 8    | NULL           |
+-------------+----------------+------+----------------+
| table_bytes |                | 0    |                |
+-------------+----------------+------+----------------+
| total_size  |                | 216  |                |
+-------------+----------------+------+----------------+

+--------------------------------+
|            setentry            |
+------------+------------+------+
| field      | type       | size |
+------------+------------+------+
| hash       | Py_hash_t  | 8    |
| key        | PyObject * | 8    |
+------------+------------+------+
| total_size |            | 16   |
+------------+------------+------+

     +-------------------------------+
     |      setentry *smalltable     |
+---++--------------------+----------++------+
| n || hash               | key      || *key |
+---++--------------------+----------++------+
| 0 || 0x0                | NULL     ||      |
| 1 || 0x0                | NULL     ||      |
| 2 || 0x0                | NULL     ||      |
| 3 || 0x0                | NULL     ||      |
| 4 || 0x24935eaa801457ac | 0xae8350 ||  c   |
| 5 || -0xf7e80ea10dd6d23 | 0xae8680 ||  t   |
| 6 || 0x0                | NULL     ||      |
| 7 || -0xc32414c7d1549f9 | 0xae82f0 ||  a   |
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
