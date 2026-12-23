[English](track_list.md) | [Русский](../../ru/examples/track_list.md)

# ListTracker examples

`ListTracker` wraps a `list` and prints a diff of its internal structure
after each mutation. The diff uses the same format as `compare()`: a
`From:`/`To:` header with `repr`, then sections like `Values changed:`
and `Iterable item removed:`.

For the meaning of `_info_*` fields and the `||` separator in array
tables, see [Legend](../legend.md).

## 1. Append

`ListTracker([1, 2, 3])` then `append(4)`. Look at:

- `ob_size: 3 => 4` — the list grew by one.
- `ob_item[3]` in `Values changed:` — slot `3` was `NULL` and now has
  an address (the new item).
- `*ob_item[3]` — the dereferenced value in slot `3` changed from empty
  to `4`.

The list already had `allocated = 4` before the append, so no resize
happened: slot `3` was reserved and just got filled.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

l = cii.ListTracker([1,2,3])
l.append(4)
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/0_out_py314.tmpl -->
```
From: [1, 2, 3]
To:   [1, 2, 3, 4]

Values changed:
  *ob_item[3]                             NULL => 4
  ob_item[3]                              NULL => 0xad7ed0
  ob_refcnt                                  4 => 2
  ob_size                                    3 => 4

```
<!-- docsub: end #code -->

## 2. Show

`tracker.show()` prints the full `inspect()` report for the wrapped list.
Look at:

- `ob_size = 4`, `allocated = 4`: the list is full, the next `append`
  will trigger a resize.
- `ob_item` has four rows, one per allocated slot; all four are in use
  (no `NULL` row at the end).

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/1_code_py314.tmpl -->
```python
l.show()
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/1_out_py314.tmpl -->
```
type: list
ptr: 0x74b1e9b9e0c0
repr: [1, 2, 3, 4]
sys.getsizeof: 88

+-----------------------------------------------------------+
|                    PyListObject *object                   |
+------------------+----------------+------+----------------+
| field            | type           | size | value          |
+------------------+----------------+------+----------------+
| ob_refcnt        | Py_ssize_t     | 8    | 6              |
| ob_type          | PyTypeObject * | 8    | 0xa8ffc0       |
| gc_head          | PyGC_Head      | 16   | PyGC_Head      |
| ob_size          | Py_ssize_t     | 8    | 4              |
| allocated        | Py_ssize_t     | 8    | 4              |
| ob_item          | PyObject **    | 8    | 0x74b1ea4463b0 |
+------------------+----------------+------+----------------+
| ob_item_table    |                | 32   |                |
| base_struct_size |                | 56   |                |
+------------------+----------------+------+----------------+
| total_size       |                | 88   |                |
+------------------+----------------+------+----------------+

     +--------------------+
     | PyObject **ob_item |
+---++--------------------++------+
| n || ptr                || *ptr |
+---++--------------------++------+
| 0 || 0xad7e70           ||  1   |
| 1 || 0xad7e90           ||  2   |
| 2 || 0xad7eb0           ||  3   |
| 3 || 0xad7ed0           ||  4   |
+---++--------------------++------+

```
<!-- docsub: end #code -->

## 3. Pop

`pop()` removes the last item. Look at:

- `ob_size: 4 => 3` — one item removed.
- `ob_item[3]` in `Values changed:` — slot `3` had an address and now is
  `NULL` (the slot is still allocated, but not in use).
- `*ob_item[3]` — the dereferenced value changed from `4` to empty.
- `allocated` does **not** change: `pop` does not shrink the capacity.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/2_code_py314.tmpl -->
```python
l.pop()
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/2_out_py314.tmpl -->
```
From: [1, 2, 3, 4]
To:   [1, 2, 3]

Values changed:
  *ob_item[3]                                4 => NULL
  ob_item[3]                          0xad7ed0 => NULL
  ob_size                                    4 => 3

```
<!-- docsub: end #code -->

## 4. Clear

`clear()` removes all items and frees the `ob_item` array. Look at:

- `ob_size: 3 => 0`, `allocated: 4 => 0` — the list is empty and the
  capacity is released.
- `_info_ptr_ob_item` in `Values changed:` — the address of `ob_item`
  becomes `NULL`, because the array is freed.
- `Iterable item removed:` — every slot `0..3` is listed with its old
  address and value; slot `3` was already `None` before `clear`, so its
  value is `None`.

After `clear()`, the list is in the same state as a freshly created
empty list: `ob_item` is `NULL`, `allocated = 0`.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/3_code_py314.tmpl -->
```python
l.clear()
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/3_out_py314.tmpl -->
```
From: [1, 2, 3]
To:   []

Values changed:
  _info_ptr_ob_item                           0x74b1ea4463b0 => NULL
  _info_tsize_ob_item_table                               32 => 0
  allocated                                                4 => 0
  ob_size                                                  3 => 0
Iterable item removed:
  *ob_item[0]                                              1
  *ob_item[1]                                              2
  *ob_item[2]                                              3
  *ob_item[3]                                           None
  ob_item[0]                                        0xad7e70
  ob_item[1]                                        0xad7e90
  ob_item[2]                                        0xad7eb0
  ob_item[3]                                          'None'

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples.tmpl -->
## See also

- [Index](../index.md) — documentation index.
- [Legend](../legend.md) — C types, column names, and `_info_*` metadata.
- [README](../../../README.md) — project overview.
<!-- docsub: end -->
