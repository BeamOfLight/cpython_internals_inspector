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
  ob_digit_ptr                               0xad7e88 => 0xad8ae8
  ob_digit[0].digit                                 1 => 100
  repr                                              1 => 100
  ptr                                        11370096 => 11373264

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
  ob_size                                           2 => 3
  ob_item_ptr                          0x7da74871e660 => 0x7da748712270
  repr                                         (1, 2) => (1, 2, 3)
  ptr                                 138157428434496 => 138157428384336
Iterable item added:
  ob_item[2]                     {'idx': 2, 'ptr': 11370160, 'value': 3}

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples.tmpl -->
## See also

- [Index](../index.md) — documentation index.
- [README](../../../README.md) — project overview.
<!-- docsub: end -->
