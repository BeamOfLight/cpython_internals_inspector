# cpython_internals_inspector — documentation

[English](index.md) | [Русский](../ru/index.md)

A tool for inspecting the internal layout of CPython objects:
dictionaries, sets, and (in future) lists, tuples, and integers.

## Contents

- [API](api.md) — public functions and trackers.
- [Building wheels locally](building_wheels.md).
- [Developemnt](development.md) — environment preparation.
- [Examples](examples/index.md) — more examples.
- [Supported types](supported_types.md) — type matrix and version support.

## Quick start

```python
import cpython_internals_inspector as cii

d = {"a": 1, "b": 2}
cii.show(d)
```

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also.tmpl -->
## See also

- [Index](index.md) — documentation index.
- [README](../../README.md) — project overview.
<!-- docsub: end -->
