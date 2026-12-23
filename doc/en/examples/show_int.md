[English](show_int.md) | [Русский](../../ru/examples/show_int.md)

# Int examples

`int` is stored as a sign plus an array of digits in base
`2**bits_per_digit` (`30` on most platforms, `15` on some). The layout
changed in 3.12: 3.11 stores `ob_size` and `ob_digit` directly, while
3.12+ packs them into `_PyLongValue long_value` with a `lv_tag` field.
The example below uses 3.14, so it shows the compact layout.

For the meaning of `_info_*` fields and the `||` separator in array
tables, see [Legend](../legend.md).

`cii.show(100)` — look at:

- `layout = compact`: the 3.12+ layout, with `lv_tag`.
- `lv_tag`: the packed value. The low two bits are the sign, the rest is
  the digit count. For `100` the sign is positive and the count is `1`.
- `ndigits = 1`, `digit_size = 4`, `bits_per_digit = 30`: one 30-bit
  digit, stored in 4 bytes.
- `ob_digit` has one element, `100`, because `100 < 2**30`.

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
sys.getsizeof: 28

+---------------------------------------------------------+
|                   PyLongObject *object                  |
+--------------------+----------------+------+------------+
| field              | type           | size | value      |
+--------------------+----------------+------+------------+
| ob_refcnt          | Py_ssize_t     | 8    | 3221225472 |
| ob_type            | PyTypeObject * | 8    | 0xa9a600   |
| ob_digit           | digit[]        | 4    | 0xad8ae8   |
| lv_tag             | uintptr_t      | 8    | 12         |
+--------------------+----------------+------+------------+
| digit_size         |                |      | 4          |
| ndigits            |                |      | 1          |
| layout             |                |      | compact    |
| bits_per_digit     |                |      | 30         |
| sign               |                |      | 0          |
| lv_tag_digit_count |                |      | 1          |
| lv_tag_sign_bits   |                |      | 0          |
+--------------------+----------------+------+------------+
| total_size         |                | 28   |            |
+--------------------+----------------+------+------------+

     +------------------+
     | digit[] ob_digit |
+---++------------------+
| n || digit            |
+---++------------------+
| 0 || 100              |
+---++------------------+

```
<!-- docsub: end #code -->

`lv_tag_digit_count` and `lv_tag_sign_bits` are the decoded parts of
`lv_tag`: the count is `lv_tag >> 3`, the sign is `lv_tag & 3`.
`ndigits` and `sign` are the same values, computed independently from
`lv_tag`, so they match. On 3.11 the table would show `ob_size` instead
of `lv_tag`, and `layout` would be `legacy (ob_size + ob_digit)`.

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples.tmpl -->
## See also

- [Index](../index.md) — documentation index.
- [Legend](../legend.md) — C types, column names, and `_info_*` metadata.
- [README](../../../README.md) — project overview.
<!-- docsub: end -->
