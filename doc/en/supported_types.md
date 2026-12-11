# Supported types

[English](supported_types.md) | [Русский](../ru/supported_types.md)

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
  contains `capacity`, `size`, `embedded`, `valid` (3.13+), and
  `values` (parallel lists `values` and `_info_values_values`).

Inside `ma_keys`, the metadata fields are:

- `_info_dk_kind` — string name of `dk_kind`: `"GENERAL"`, `"UNICODE"`,
  or `"SPLIT"`.
- `_info_dk_indices` — parallel list of string labels (`"EMPTY"`,
  `"DUMMY"`, or `str(index)`) for `dk_indices`.
- `_info_ptr_dk_indices`, `_info_type_dk_indices` — address and C type of
  `dk_indices`.
- `_info_dk_indices_elem_size`, `_info_dk_indices_elem_type` — size and
  type name of one element of `dk_indices`.
- `_info_values_dk_entries` — parallel list of real keys and values for
  `dk_entries` (each element is `{me_key, me_value}` or `None`).
- `_info_dk_entries_elem_size`, `_info_dk_entries_elem_type` — size and
  type name of one entry of `dk_entries`.

See [Legend](legend.md) for the difference between real fields and
`_info_*` metadata.

## `set` and `frozenset`

For `set` and `frozenset`, `get_structure` returns a `SetStructure` with:

- `fill` — number of filled slots (active + dummy).
- `used` — number of active entries.
- `mask` — mask for table index.
- `hash` — cached hash (frozenset only; `-1` if not computed).
- `finger` — search finger.
- `table` — hash table with `mask + 1` entries; each element is
  `{hash, key}`.
- `_info_values_table` — parallel list of key addresses for `table`
  (`PyLong` or `None`).
- `smalltable` — fixed-size small table (`PySet_MINSIZE` = 8 entries);
  each element is `{hash, key}`.
- `_info_values_smalltable` — parallel list of key addresses for
  `smalltable`.
- `weakreflist` — flat list of addresses of weakref objects attached to
  the set (`[]` if none).

Empty and deleted slots have `key == None` in `table`/`smalltable` and
`None` in `_info_values_table`/`_info_values_smalltable`.

## `list`

For `list`, `get_structure` returns a `ListStructure` with:

- `ob_size` — number of items in the list.
- `allocated` — number of slots allocated in `ob_item[]` (>= `ob_size`).
- `ob_item` — array of `PyObject *` addresses with `allocated` slots;
  only the first `ob_size` are in use.
- `_info_values_ob_item` — parallel list of real values for `ob_item`
  (same length as `ob_item`); `None` for slots beyond `ob_size`.

Both `ob_item` and `_info_values_ob_item` have length `allocated`. Slots
in `[ob_size, allocated)` are `None` in both lists.

## `tuple`

For `tuple`, `get_structure` returns a `TupleStructure` with:

- `ob_size` — number of items in the tuple.
- `ob_item` — array of `PyObject *` addresses with `ob_size` slots.
- `_info_values_ob_item` — parallel list of real values for `ob_item`.
- `ob_hash` — cached hash of the tuple (3.14+; `-1` if not computed).

Unlike `list`, `tuple` has no separate `allocated` field: the size is
fixed at creation, so both `ob_item` and `_info_values_ob_item` have
length `ob_size`.

## `int`

For `int`, `get_structure` returns an `IntStructure` with:

- `_info_ndigits` — number of digits in `ob_digit[]`.
- `_info_sign` — 0 for positive, 1 for zero, 2 for negative.
- `_info_digit_size` — size of one digit in bytes (`sizeof(digit)`).
- `_info_bits_per_digit` — number of bits per digit (`PyLong_SHIFT`).
- `ob_digit` — list of digits (base `2**_info_bits_per_digit`).
- `_info_layout` — internal layout marker:
  `"legacy (ob_size + ob_digit)"` for 3.11,
  `"compact (_PyLongValue with lv_tag)"` for 3.12+.

The set of fields depends on the CPython version:

- 3.11: `ob_size` (sign and digit count).
- 3.12+: `lv_tag`, `_info_lv_tag_sign_bits`, `_info_lv_tag_digit_count`.

See [Legend](legend.md) for the difference between real fields and
`_info_*` metadata.

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also.tmpl -->
## See also

- [Index](index.md) — documentation index.
- [Legend](legend.md) — C types, column names, and `_info_*` metadata.
- [README](../../README.md) — project overview.
<!-- docsub: end -->
