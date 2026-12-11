# cpython_internals_inspector — documentation

[English](index.md) | [Русский](../ru/index.md)

Inspect CPython internal structures (dict, set, list, tuple, int): layout, pointers, probing emulation, and diff after mutations. Human-readable PrettyTable reports. CPython 3.11–3.15, internal headers, not a stable API.

## Contents

- [Legend](legend.md) — C types, column names, and `_info_*` metadata.
- [API](api.md) — public functions and trackers.
- [Supported types](supported_types.md) — type matrix and version support.
- [Examples](examples/index.md) — dict, set, list, tuple, int, compare, trackers.
- [Building wheels locally](building_wheels.md).
- [Development](development.md) — environment preparation.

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
- [Legend](legend.md) — C types, column names, and `_info_*` metadata.
- [README](../../README.md) — project overview.
<!-- docsub: end -->
