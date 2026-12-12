[English](index.md) | [Русский](../../../ru/examples/track_dict/index.md)

# DictTracker examples

`DictTracker` wraps a `dict` and prints a diff of its internal structure
after each mutation. For `__getitem__`, `__setitem__`, and `__delitem__`,
it also prints the probing steps before the diff.

- [Common](common.md) — add, set, pop, clear, and the `UNICODE` →
  `GENERAL` transition.
- [Probing](probing.md) — probing steps for found, not-found, and
  colliding keys.

For the meaning of `_info_*` fields and the `||` separator in array
tables, see [Legend](../../legend.md).

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples_subdir.tmpl -->
## See also

- [Index](../../index.md) — documentation index.
- [Legend](../../legend.md) — C types, column names, and `_info_*` metadata.
- [README](../../../../README.md) — project overview.
<!-- docsub: end -->
