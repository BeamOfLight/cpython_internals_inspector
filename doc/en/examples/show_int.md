[English](show_int.md) | [Русский](../../ru/examples/show_int.md)

# Int examples

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_int/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show(100)
```
<!-- docsub: end #code -->

Output:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_int/0_out_py314.tmpl -->
```
type: int
ptr: 0xad8ad0
repr: 100

+--------------------------------------------------------------------------------------+
|                                 PyLongObject *object                                 |
+-----------+--------------------+----------+------------------------------------------+
| type      | field              | value    | comment                                  |
+-----------+--------------------+----------+------------------------------------------+
| digit *   | ob_digit           | 0xad8ae8 | Array of digits (base 2**PyLong_SHIFT).  |
|           |                    |          | The least significant digit is           |
|           |                    |          | ob_digit[0].                             |
| uintptr_t | lv_tag             | 12       | uintptr_t lv_tag (3.12+ only):           |
+-----------+--------------------+----------+------------------------------------------+
|           | digit_size         | 4        | Size of one digit in bytes               |
|           |                    |          | (sizeof(digit)).                         |
|           | ndigits            | 1        | Number of digits in ob_digit[].          |
|           | layout             | compact  | Internal layout of PyLongObject: compact |
|           |                    |          | (_PyLongValue with lv_tag)               |
|           | bits_per_digit     | 30       | Number of bits per digit (PyLong_SHIFT). |
|           |                    |          | 30 on most platforms, 15 on some.        |
|           | sign               | 0        | Sign: 0 — positive, 1 — zero, 2 —        |
|           |                    |          | negative.                                |
|           | lv_tag_digit_count | 1        | Digit count extracted from lv_tag        |
|           |                    |          | (lv_tag >> 3).                           |
|           | lv_tag_sign_bits   | 0        | Sign bits extracted from lv_tag (lv_tag  |
|           |                    |          | & 3).                                    |
+-----------+--------------------+----------+------------------------------------------+

     +-----------------+
     | digit *ob_digit |
+---++-----------------+
| n || digit           |
+---++-----------------+
| 0 || 100             |
+---++-----------------+

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples.tmpl -->
## See also

- [Index](../index.md) — documentation index.
- [README](../../../README.md) — project overview.
<!-- docsub: end -->
