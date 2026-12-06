[English](supported_types.md) | [Русский](../ru/supported_types.md)

# Supported types

## Matrix

| Type              | 3.11 | 3.12 | 3.13 | 3.14 | 3.15 |
|-------------------|:----:|:----:|:----:|:----:|:----:|
| `dict`            |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `set`/`frozenset` |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `list`            |  🚧  |  🚧  |  🚧  |  🚧  |  🚧  |
| `tuple`           |  🚧  |  🚧  |  🚧  |  🚧  |  🚧  |
| `int`             |  🚧  |  🚧  |  🚧  |  🚧  |  🚧  |

✅ — implemented, 🚧 — planned.

## Limitations

- Works only with CPython 3.11 – 3.15.
- Uses internal headers (`Include/internal/pycore_dict.h`,
  `pycore_setobject.h`, etc.), which are not a stable API. The build is
  tied to a specific CPython version and may break when moving to another
  minor version.
- Does not support free-threaded builds (`Py_GIL_DISABLED`).

## `dict`

For `dict`, `get_structure` returns a `DictStructure` with:

- `ma_used` — number of items.
- `ma_keys` — `PyDictKeysObject` fields: `dk_refcnt`, `dk_log2_size`,
  `dk_log2_index_bytes`, `dk_kind`, `dk_version`, `dk_usable`,
  `dk_nentries`, `dk_indices` (hash table), `dk_entries` (entries array).
- `ma_values` — present only for split dicts (`__dict__` of instances);
  contains `capacity`, `size`, `embedded`, `valid`, and `values`.

The `dk_kind` field takes one of `GENERAL`, `UNICODE`, or `SPLIT`.

## `set` and `frozenset`

For `set` and `frozenset`, `get_structure` returns a `SetStructure` with:

- `fill` — number of filled slots (active + dummy).
- `used` — number of active entries.
- `mask` — mask for table index.
- `hash` — cached hash (frozenset only; `-1` if not computed).
- `finger` — search finger.
- `table` — hash table with `mask + 1` entries.
- `smalltable` — fixed-size small table (`PySet_MINSIZE` = 8 entries).

Each `setentry` has `idx`, `hash`, `key_ptr`, and `key`. Empty and deleted
slots have `key == None` and `key_ptr == None`.

## See also

[README](../../README.md) — project overview.
[GitHub repository.](https://github.com/BeamOfLight/cpython_internals_inspector)