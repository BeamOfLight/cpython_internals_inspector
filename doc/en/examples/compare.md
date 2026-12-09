[English](compare.md) | [Русский](../../ru/examples/compare.md)

# Compare examples

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_compare/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.compare(1, 100)
```
<!-- docsub: end #code -->

Output:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_compare/0_out_py314.tmpl -->
```
Values changed:
  _info_ptr_ob_digit                                   0xad7e88 => 0xad8ae8
  ob_digit[0]                                                 1 => 100
  _info_repr                                                  1 => 100
  _info_ptr                                            0xad7e70 => 0xad8ad0

```
<!-- docsub: end #code -->

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_compare/1_code_py314.tmpl -->
```python
cii.compare((1,2),(1,2,3))
```
<!-- docsub: end #code -->

Output:
<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_compare/1_out_py314.tmpl -->
```
Values changed:
  ob_hash                                       0xcebbabac205f9f43 => 0x7589b9fe71bcceb
  ob_size                                                     2 => 3
  _info_ptr_ob_item                              0x72636d11e4e0 => 0x72636d1121d0
  _info_repr                                             (1, 2) => (1, 2, 3)
  _info_ptr                                      0x72636d11e4c0 => 0x72636d1121b0
Iterable item added:
  ob_item[2]                                    11370160
  _info_values_ob_item[2]                       3

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples.tmpl -->
## See also

- [Index](../index.md) — documentation index.
- [README](../../../README.md) — project overview.
<!-- docsub: end -->
