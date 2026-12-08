[English](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/en/examples/show_list.md) | [Русский](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/examples/show_list.md)

# List examples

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
ptr: 0x7c2000499f80
repr: [1, 2, 3]

+----------------------------------------------------------------------------------------------------------+
|                                           PyListObject *object                                           |
+-------------+-----------+----------------+---------------------------------------------------------------+
| type        | field     | value          | comment                                                       |
+-------------+-----------+----------------+---------------------------------------------------------------+
| Py_ssize_t  | ob_size   | 3              | Number of items in the list (len of the list).                |
| Py_ssize_t  | allocated | 4              | Number of slots allocated in ob_item[]. ob_size <= allocated. |
|             |           |                | Resize is triggered when ob_size == allocated.                |
| PyObject ** | ob_item   | 0x7c1ffff6ccd0 | Array of PyObject * pointers with allocated slots.            |
|             |           |                | Only the first ob_size slots are in use; the rest are NULL.   |
+-------------+-----------+----------------+---------------------------------------------------------------+

+------------------------------+
|      PyObject **ob_item      |
+---+----------+---------------+
| n | ptr      | comment_value |
+---+----------+---------------+
| 0 | 0xad7e70 | 1             |
| 1 | 0xad7e90 | 2             |
| 2 | 0xad7eb0 | 3             |
| 3 | NULL     |               |
+---+----------+---------------+

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples.tmpl -->
## See also

- [Index](../index.md) — documentation index.
- [README](../../../README.md) — project overview.
- [GitHub repository.](https://github.com/BeamOfLight/cpython_internals_inspector)
<!-- docsub: end -->
