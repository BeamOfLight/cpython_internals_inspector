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
ptr: 0x738683716160
repr: (1, 2, 3)

+-----------------------------------------------------------------------------------+
|                               PyTupleObject *object                               |
+-------------+---------+----------------+------------------------------------------+
| type        | field   | value          | comment                                  |
+-------------+---------+----------------+------------------------------------------+
| Py_ssize_t  | ob_size | 3              | Number of items in the tuple (len of the |
|             |         |                | tuple).                                  |
| PyObject ** | ob_item | 0x738683716180 | Array of PyObject * pointers with        |
|             |         |                | ob_size slots. A tuple is immutable, so  |
|             |         |                | ob_size is fixed at creation and there   |
|             |         |                | is no separate allocated capacity.       |
+-------------+---------+----------------+------------------------------------------+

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
