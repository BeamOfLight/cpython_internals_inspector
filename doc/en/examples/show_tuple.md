[English](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/en/examples/show_tuple.md) | [Русский](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/examples/show_tuple.md)

# Tuple examples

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
ptr: 0x7180c561a250
repr: (1, 2, 3)

+-------------------------------------------------------------------------------------------------+
|                                      PyTupleObject *object                                      |
+-------------+---------+----------------+--------------------------------------------------------+
| type        | field   | value          | comment                                                |
+-------------+---------+----------------+--------------------------------------------------------+
| Py_ssize_t  | ob_size | 3              | Number of items in the tuple (len of the tuple).       |
| PyObject ** | ob_item | 0x7180c561a270 | Array of PyObject * pointers with ob_size slots.       |
|             |         |                | A tuple is immutable, so ob_size is fixed at creation  |
|             |         |                | and there is no separate allocated capacity.           |
+-------------+---------+----------------+--------------------------------------------------------+

+------------------------------+
|      PyObject **ob_item      |
+---+----------+---------------+
| n | ptr      | comment_value |
+---+----------+---------------+
| 0 | 0xad7e70 | 1             |
| 1 | 0xad7e90 | 2             |
| 2 | 0xad7eb0 | 3             |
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
