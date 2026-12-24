[English](show_tuple.md) | [Русский](../../ru/examples/show_tuple.md)

# Tuple examples

A `tuple` is immutable, so it has no `allocated` field: `ob_size` is
fixed at creation, and `ob_item` has exactly `ob_size` slots. There are
no empty slots at the end, unlike `list`.

For the meaning of `_info_*` fields and the `||` separator in array
tables, see [Legend](../legend.md).

`cii.show((1, 2, 3))` — look at:

- `ob_size = 3`: three items, fixed at creation.
- `ob_item` has exactly `ob_size` rows (not `allocated`, unlike `list`),
  because there is no separate `allocated` capacity.
- `*ptr` shows the dereferenced values: `1`, `2`, `3`.

On 3.14+ there is also `ob_hash`: the cached hash of the tuple (`-1` if
not computed). On 3.11–3.13 `ob_hash` is absent.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_tuple/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show((1,2,3))
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_tuple/0_out_py314.tmpl -->
```
type: tuple
ptr: 0x7ae0439161b0
repr: (1, 2, 3)
sys.getsizeof: 72

+------------------------------------------------------------+
|                   PyTupleObject *object                    |
+-------------------+----------------+------+----------------+
| field             | type           | size | value          |
+-------------------+----------------+------+----------------+
| ob_refcnt         | Py_ssize_t     | 8    | 6              |
| ob_type           | PyTypeObject * | 8    | 0xa9a120       |
| gc_head           | PyGC_Head      | 16   | PyGC_Head      |
| ob_size           | Py_ssize_t     | 8    | 3              |
| ob_item           | PyObject **    | 8    | 0x7ae0439161d0 |
+-------------------+----------------+------+----------------+
| ob_item_bytes     |                | 24   |                |
| base_struct_bytes |                | 48   |                |
+-------------------+----------------+------+----------------+
| total_size        |                | 72   |                |
+-------------------+----------------+------+----------------+

     +--------------------+
     | PyObject **ob_item |
+---++--------------------++------+
| n || ptr                || *ptr |
+---++--------------------++------+
| 0 || 0xad7e70           ||  1   |
| 1 || 0xad7e90           ||  2   |
| 2 || 0xad7eb0           ||  3   |
+---++--------------------++------+

```
<!-- docsub: end #code -->

The `ob_item` table has exactly `ob_size` rows, one per item. There is
no `NULL` row at the end because `tuple` has no spare capacity: the size
is fixed when the tuple is created. On 3.14+ the object table would also
show `ob_hash`, the cached hash of the tuple.

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples.tmpl -->
## See also

- [Index](../index.md) — documentation index.
- [Legend](../legend.md) — C types, column names, and `_info_*` metadata.
- [README](../../../README.md) — project overview.
<!-- docsub: end -->
