# Building wheels locally

[English](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/en/building_wheels.md) | [Русский](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/building_wheels.md)

To build a wheel for a specific Python version locally, use `cibuildwheel`.
This is the same tool used in CI, so the result matches what gets published.

## Prerequisites

- **Docker** (or Podman) must be running. On Linux, `cibuildwheel`
  builds inside a `manylinux` container by default.
- `cibuildwheel` can be run without installing it globally via `uvx`.

## Build for CPython 3.14 (Linux/macOS)

```bash
CIBW_BUILD="cp314-*" uvx cibuildwheel --output-dir wheelhouse
```

The resulting wheel appears in `wheelhouse/`, e.g.:

```
wheelhouse/cpython_internals_inspector-0.1.0-cp314-cp314-manylinux...whl
```

## Build for another version

Replace the selector to target a different Python version:

```bash
# CPython 3.13
CIBW_BUILD="cp313-*" uvx cibuildwheel --output-dir wheelhouse
```

## Notes

- The `CIBW_BUILD` selector overrides any `build` setting in
  `pyproject.toml`, so only the requested version is built.
- Because the project uses internal CPython headers
  (`Include/internal/pycore_dict.h`), the wheel is tied to the exact
  CPython version it was built against. A wheel built for `cp313`
  will not load in `cp314` and vice versa.

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also.tmpl -->
## See also

- [README](../../README.md) — project overview.
- [GitHub repository.](https://github.com/BeamOfLight/cpython_internals_inspector)
<!-- docsub: end -->
