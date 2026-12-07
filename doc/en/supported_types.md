[English](supported_types.md) | [Русский](../ru/supported_types.md)

# Supported types

## Matrix

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/supported_types_header.tmpl -->
<!-- docsub: include templates/static/common/supported_types_matrix.tmpl -->
<!-- docsub: include templates/static/en/supported_types_footer.tmpl -->
| Type              | 3.11 | 3.12 | 3.13 | 3.14 | 3.15 |
|-------------------|:----:|:----:|:----:|:----:|:----:|
| `dict`            |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `set`/`frozenset` |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `list`            |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `tuple`           |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |
| `int`             |  ✅  |  ✅  |  ✅  |  ✅  |  ✅  |

✅ — implemented, 🚧 — planned.
<!-- docsub: end -->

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

## `list`

For `list`, `get_structure` returns a `ListStructure` with:

- `ob_size` — number of items in the list.
- `allocated` — number of slots allocated in `ob_item[]` (>= `ob_size`).
- `ob_item` — array of `PyObject *` pointers with `allocated` slots;
  only the first `ob_size` are in use.

Each `ob_item` entry has `idx`, `ptr`, and `value`.

## `tuple`

For `tuple`, `get_structure` returns a `TupleStructure` with:

- `ob_size` — number of items in the tuple.
- `ob_item` — array of `PyObject *` pointers with `ob_size` slots.

Unlike `list`, `tuple` has no separate `allocated` field: the size is
fixed at creation.

## `int`

For `int`, `get_structure` returns an `IntStructure` with:

- `ndigits` — number of digits in `ob_digit[]`.
- `sign` — 0 for positive, 1 for zero, 2 for negative.
- `digit_size` — size of one digit in bytes (`sizeof(digit)`).
- `bits_per_digit` — number of bits per digit (`PyLong_SHIFT`).
- `ob_digit` — array of digits (base `2**bits_per_digit`).
- `layout` — internal layout marker: `"legacy (ob_size + ob_digit)"` for
  3.11, `"compact (_PyLongValue with lv_tag)"` for 3.12+.

The set of fields depends on the CPython version:

- 3.11: `ob_size` (sign and digit count).
- 3.12+: `lv_tag`, `lv_tag_sign_bits`, `lv_tag_digit_count`.

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also.tmpl -->
## See also

- [README](../../README.md) — project overview.
- [GitHub repository.](https://github.com/BeamOfLight/cpython_internals_inspector)
<!-- docsub: end -->
