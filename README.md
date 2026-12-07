[English](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/README.md) | [Русский](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/README.ru.md)

# cpython_internals_inspector

[![PyPI Version](https://img.shields.io/pypi/v/cpython_internals_inspector)](https://pypi.org/project/cpython-internals-inspector/)
[![PyPI Python Version](https://img.shields.io/pypi/pyversions/cpython-internals-inspector)](https://pypi.org/project/cpython-internals-inspector/)
[![PyPI Wheel](https://img.shields.io/pypi/wheel/cpython-internals-inspector)](https://pypi.org/project/cpython-internals-inspector/)
[![codecov](https://codecov.io/gh/BeamOfLight/cpython_internals_inspector/branch/main/graph/badge.svg)](https://codecov.io/gh/BeamOfLight/cpython_internals_inspector)
[![License](https://img.shields.io/badge/license-MIT-yellow.svg?style=flat)](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/LICENSE)


A tool for inspecting the internal layout of CPython objects:
dictionaries, sets, frozensets.

## ⚠️ Limitations

- Works **only with CPython 3.11 - 3.15**.
- Uses **internal headers** (`Include/internal/pycore_dict.h`), which are
  not a stable API. The build is tied to a specific CPython version and may
  break when moving to another minor version.
- Does not support free-threaded builds (`Py_GIL_DISABLED`).

## Supported types

| Type              | 3.11 | 3.12 | 3.13 | 3.14 | 3.15 |
|-------------------|:----:|:----:|:----:|:----:|:----:|
| `dict`            |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `set`/`frozenset` |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `list`            |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `tuple`           |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `int`             |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |

✅ — implemented, 🚧 — planned.

## Installation

```bash
pip install cpython_internals_inspector
```

Building from source requires a local copy of the CPython sources for the
matching version (for `Include/internal`).

## Usage

```python
import cpython_internals_inspector as cii

cii.show(set("cat"))
```

Output:
```
<!-- docsub: begin -->
<!-- docsub: exec python -c "import cpython_internals_inspector as cii; cii.show(set("cat"))" -->
<!-- docsub: end -->
```

## Documentation

- [API](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/en/api.md)
- [Supported types](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/en/supported_types.md)
- [More examples](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/en/examples/index.md).
- [Building wheels locally](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/en/building_wheels.md).

## Development

```bash
uv sync --group dev
pre-commit install
pytest
```

## License

MIT. See [LICENSE](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/LICENSE).
