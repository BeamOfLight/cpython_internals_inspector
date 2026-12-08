[English](index.md) | [Русский](../ru/index.md)

# cpython_internals_inspector — documentation

A tool for inspecting the internal layout of CPython objects:
dictionaries, sets, and (in future) lists, tuples, and integers.

## Contents

- [API](api.md) — public functions and trackers.
- [Supported types](supported_types.md) — type matrix and version support.
- [Examples](examples/index.md) — more examples.
- [Building wheels locally](building_wheels.md).

## Quick start

```python
import cpython_internals_inspector as cii

d = {"a": 1, "b": 2}
cii.show(d)
```

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also.tmpl -->
## See also

- [README](../../README.md) — project overview.
- [GitHub repository.](https://github.com/BeamOfLight/cpython_internals_inspector)
<!-- docsub: end -->
