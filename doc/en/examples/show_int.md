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
