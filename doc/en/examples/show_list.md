[English](show_list.md) | [Русский](../../ru/examples/show_list.md)

# List examples

A `list` has two sizes: `ob_size` (number of items in use) and
`allocated` (number of slots allocated in `ob_item[]`). When
`ob_size == allocated`, the next `append` triggers a resize.

For the meaning of `_info_*` fields and the `||` separator in array
tables, see [Legend](../legend.md).

`cii.show([1, 2, 3])` — look at:

- `ob_size = 3`, `allocated = 4`: three items in use, four slots
  allocated. The next `append` will trigger a resize.
- `ob_item` has `allocated` rows (one per allocated slot). Slots
  `0..ob_size-1` contain addresses, slots `ob_size..allocated-1` are
  `NULL` (allocated but unused).
- `*ptr` shows the dereferenced value for each slot: for used slots it
  is the item value, for the `NULL` slot it is empty.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_list/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show([1,2,3])
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_list/0_out_py314.tmpl -->
```
type: list
ptr: 0x7bb99549a0c0
repr: [1, 2, 3]

+-------------------------------------------------------------------------------------+
|                                 PyListObject *object                                |
+-------------+-----------+----------------+------------------------------------------+
| type        | field     | value          | comment                                  |
+-------------+-----------+----------------+------------------------------------------+
| Py_ssize_t  | ob_size   | 3              | Number of items in the list (len of the  |
|             |           |                | list).                                   |
| Py_ssize_t  | allocated | 4              | Number of slots allocated in ob_item[].  |
|             |           |                | ob_size <= allocated. Resize is          |
|             |           |                | triggered when ob_size == allocated.     |
| PyObject ** | ob_item   | 0x7bb994585330 | Array of PyObject * pointers with        |
|             |           |                | allocated slots. Only the first ob_size  |
|             |           |                | slots are in use; the rest are NULL.     |
+-------------+-----------+----------------+------------------------------------------+

     +--------------------+
     | PyObject **ob_item |
+---++--------------------++------+
| n || ptr                || *ptr |
+---++--------------------++------+
| 0 || 0xad7e70           ||  1   |
| 1 || 0xad7e90           ||  2   |
| 2 || 0xad7eb0           ||  3   |
| 3 || NULL               ||      |
+---++--------------------++------+

```
<!-- docsub: end #code -->

The `ob_item` table has `allocated` rows, not `ob_size` rows. The last
row (`n = ob_size`) is `NULL` — a slot reserved for a future `append`.
If you append a fourth item, `ob_size` becomes `4`, `allocated` stays
the same (no resize yet), and the last row gets an address. Only when
`ob_size` reaches `allocated` (e.g. after a fifth `append`) does the
list resize and `allocated` grows.

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples.tmpl -->
## See also

- [Index](../index.md) — documentation index.
- [Legend](../legend.md) — C types, column names, and `_info_*` metadata.
- [README](../../../README.md) — project overview.
<!-- docsub: end -->
