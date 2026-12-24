[English](compare.md) | [Русский](../../ru/examples/compare.md)

# Compare examples

`compare(obj1, obj2)` prints the diff between two snapshots of the same
type. The output starts with a `From:`/`To:` header showing the `repr`
of both objects, then lists sections with what changed: `Values changed:`,
`Iterable item added:`, `Dictionary item added:`, `Iterable item
removed:`.

Fields starting with `_info_` are metadata, not real struct fields; see
[Legend](../legend.md). By default `_info_*`-only changes are hidden
(`show_info=False`), but `_info_repr` is always shown in the header.

The example compares two tuples of different lengths: `("a", "b")` and
`(1,)`. Look at:

- `From:`/`To:` — the `repr` of both objects.
- `ob_size: 2 => 1` — the tuple shrank from two items to one.
- `ob_item[0]` in `Values changed:` — the address in slot `0` changed
  (the object in slot `0` is different).
- `*ob_item[0]` in `Values changed:` — the value in slot `0` changed
  from `a` to `1`.
- `Iterable item removed:` with `ob_item[1]` and `*ob_item[1]` — slot
  `1` was removed; its address and value are shown, but there is no
  "new value".
- `ob_hash` in `Values changed:` — the cached hash changed (3.14+).
- `_info_ptr`, `_info_ptr_ob_item` — metadata (addresses of the object
  and of `ob_item`); they change because the objects are different.
  Use `show_info=True` to keep `_info_*`-only changes in the diff.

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
From: 1
To:   100

Values changed:
  _info_ptr                                   0xad7e70 => 0xad8ad0
  _info_ptr__ob_digit                         0xad7e88 => 0xad8ae8
  ob_digit[0]                                        1 => 100

```
<!-- docsub: end #code -->

`Values changed:` lists fields that exist in both snapshots but have
different values. `Iterable item removed:` lists array slots that are
present in the old snapshot and absent in the new one. For a removal,
there is no "new value" — only the old value is shown. If you compare
objects of different Python types, `compare()` raises `TypeError` before
printing anything.

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples.tmpl -->
## See also

- [Index](../index.md) — documentation index.
- [Legend](../legend.md) — C types, column names, and `_info_*` metadata.
- [README](../../../README.md) — project overview.
<!-- docsub: end -->
