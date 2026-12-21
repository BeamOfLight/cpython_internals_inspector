[English](show_dict.md) | [Русский](../../ru/examples/show_dict.md)

# Dictionary examples

A `dict` has three storage modes: `GENERAL` (non-string keys), `UNICODE`
(all keys are strings), and `SPLIT` (shared keys for instance
`__dict__`). The mode is shown in `dk_kind` (numeric) and in the
`dk_kind` metadata row (`GENERAL`/`UNICODE`/`SPLIT`). The examples below
show all three modes.

For the meaning of `_info_*` fields and the `||` separator in array
tables, see [Legend](../legend.md).

## General-mode

`{1: 1}` uses an integer key, so the dict is in `GENERAL` mode. Look at:

- `dk_kind = 0` and the metadata row `dk_kind = GENERAL`.
- `dk_entries_elem_size = 24`, because `PyDictKeyEntry` stores `me_hash`,
  `me_key`, and `me_value`.
- `dk_entries` has a `hash` column: the hash is stored in the entry.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_dict_general/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show({1:1})
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_dict_general/0_out_py314.tmpl -->
```
type: dict
ptr: 0x70734d99ed00
repr: {1: 1}

+-------------------------------------------------+
|               PyDictObject *object              |
+--------------------+-----------+----------------+
| type               | field     | value          |
+--------------------+-----------+----------------+
| Py_ssize_t         | ma_used   | 1              |
| PyDictKeysObject * | ma_keys   | 0x70734c6d6970 |
| PyDictValues *     | ma_values | NULL           |
+--------------------+-----------+----------------+

+----------------------------------------------------+
|             PyDictKeysObject *ma_keys              |
+------------+----------------------+----------------+
| type       | field                | value          |
+------------+----------------------+----------------+
| Py_ssize_t | dk_refcnt            | 1              |
| uint8_t    | dk_log2_size         | 3              |
| uint8_t    | dk_log2_index_bytes  | 3              |
| uint8_t    | dk_kind              | 0              |
| uint32_t   | dk_version           | 0              |
| Py_ssize_t | dk_usable            | 4              |
| Py_ssize_t | dk_nentries          | 1              |
| char[]     | dk_indices           | 0x70734c6d6990 |
+------------+----------------------+----------------+
|            | dk_indices_elem_size | 1              |
|            | dk_entries_elem_size | 24             |
|            | dk_kind              | GENERAL        |
|            | dk_size              | 8              |
|            | dk_index_bytes       | 8              |
+------------+----------------------+----------------+

     +------------+
     |  int8_t[]  |
     | dk_indices |
+---++------------+
| n || ix         |
+---++------------+
| 0 || EMPTY      |
| 1 || 0          |
| 2 || EMPTY      |
| 3 || EMPTY      |
| 4 || EMPTY      |
| 5 || EMPTY      |
| 6 || EMPTY      |
| 7 || EMPTY      |
+---++------------+

     +-----------------------------+
     | PyDictKeyEntry[] dk_entries |
+---++------+----------+-----------++---------+-----------+
| n || hash |  me_key  |  me_value || *me_key | *me_value |
+---++------+----------+-----------++---------+-----------+
| 0 || 0x1  | 0xad7e70 |  0xad7e70 ||    1    |     1     |
+---++------+----------+-----------++---------+-----------+

```
<!-- docsub: end #code -->

In `dk_indices`, one slot contains `0` (the index of the only entry),
the rest are `EMPTY`. That slot points to `dk_entries[0]`, which has a
`hash` column (the hash of the key), `me_key` and `me_value` (addresses),
and the metadata columns `*me_key` and `*me_value` (dereferenced values).
For `{1: 1}` both dereferenced values are `1`.

## Unicode-mode

`dict(a=1)` uses a string key, so the dict is in `UNICODE` mode. Look at:

- `dk_kind = 1` and the metadata row `dk_kind = UNICODE`.
- `dk_entries_elem_size = 16`, because `PyDictUnicodeEntry` stores only
  `me_key` and `me_value` — the hash is cached inside the `str` object.
- `dk_entries` has no `hash` column, but has `hash_from_key`: the hash
  is computed from the key on the fly.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_dict_unicode/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show(dict(a=1))
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_dict_unicode/0_out_py314.tmpl -->
```
type: dict
ptr: 0x7c8c02a22980
repr: {'a': 1}

+-------------------------------------------------+
|               PyDictObject *object              |
+--------------------+-----------+----------------+
| type               | field     | value          |
+--------------------+-----------+----------------+
| Py_ssize_t         | ma_used   | 1              |
| PyDictKeysObject * | ma_keys   | 0x7c8c019213b0 |
| PyDictValues *     | ma_values | NULL           |
+--------------------+-----------+----------------+

+----------------------------------------------------+
|             PyDictKeysObject *ma_keys              |
+------------+----------------------+----------------+
| type       | field                | value          |
+------------+----------------------+----------------+
| Py_ssize_t | dk_refcnt            | 1              |
| uint8_t    | dk_log2_size         | 3              |
| uint8_t    | dk_log2_index_bytes  | 3              |
| uint8_t    | dk_kind              | 1              |
| uint32_t   | dk_version           | 0              |
| Py_ssize_t | dk_usable            | 4              |
| Py_ssize_t | dk_nentries          | 1              |
| char[]     | dk_indices           | 0x7c8c019213d0 |
+------------+----------------------+----------------+
|            | dk_indices_elem_size | 1              |
|            | dk_entries_elem_size | 16             |
|            | dk_kind              | UNICODE        |
|            | dk_size              | 8              |
|            | dk_index_bytes       | 8              |
+------------+----------------------+----------------+

     +------------+
     |  int8_t[]  |
     | dk_indices |
+---++------------+
| n || ix         |
+---++------------+
| 0 || EMPTY      |
| 1 || EMPTY      |
| 2 || EMPTY      |
| 3 || 0          |
| 4 || EMPTY      |
| 5 || EMPTY      |
| 6 || EMPTY      |
| 7 || EMPTY      |
+---++------------+

     +---------------------------------+
     | PyDictUnicodeEntry[] dk_entries |
+---++----------------+----------------++---------+-----------+--------------------+
| n ||     me_key     |    me_value    || *me_key | *me_value |   hash_from_key    |
+---++----------------+----------------++---------+-----------+--------------------+
| 0 ||    0xae82f0    |    0xad7e70    ||    a    |     1     | 0x1074fd4c378c7fb3 |
+---++----------------+----------------++---------+-----------+--------------------+

```
<!-- docsub: end #code -->

`hash_from_key` is computed by the inspector via `hash(me_key)`, because
`PyDictUnicodeEntry` does not store the hash. The `*me_key` and
`*me_value` columns show the dereferenced key and value: `a` and `1`.

## Split-mode

`vars(obj)` returns the instance `__dict__`, which uses a `SPLIT` table:
keys are shared across all instances of `MyClass`, and values are stored
per instance. Look at:

- `dk_kind = 2` and the metadata row `dk_kind = SPLIT`.
- `dk_refcnt` is greater than `1`: the keys object is shared between the
  instance `__dict__` and, possibly, the class's own dict.
- `dk_log2_size = 6`: the table has `2**6 = 64` slots, because split
  tables are allocated with room for all class attributes (up to 30).
- `dk_indices` is split into four tables by the inspector because 64
  slots do not fit in one column; each table has its own `n || ix` pair.
- `dk_entries` has `me_value = NULL` for all entries: in `SPLIT` mode,
  values are not stored in `dk_entries`, they are stored in
  `ma_values.values`.
- `ma_values` is present (not `NULL`): it shows `capacity`, `size`,
  `embedded`, `valid`, and the parallel lists `values` (addresses) and
  `_info_values_values` (real values).

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_dict_split/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

class MyClass:
    def __init__(self, a, b):
        self.a = a
        self.b = b
obj = MyClass(1, 2)

cii.show(vars(obj))
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_dict_split/0_out_py314.tmpl -->
```
type: dict
ptr: 0x77bcf2e9ac80
repr: {'a': 1, 'b': 2}

+-------------------------------------------------+
|               PyDictObject *object              |
+--------------------+-----------+----------------+
| type               | field     | value          |
+--------------------+-----------+----------------+
| Py_ssize_t         | ma_used   | 2              |
| PyDictKeysObject * | ma_keys   | 0x1cbeab60     |
| PyDictValues *     | ma_values | 0x77bcf2e8b780 |
+--------------------+-----------+----------------+

+------------------------------------------------+
|           PyDictKeysObject *ma_keys            |
+------------+----------------------+------------+
| type       | field                | value      |
+------------+----------------------+------------+
| Py_ssize_t | dk_refcnt            | 2          |
| uint8_t    | dk_log2_size         | 6          |
| uint8_t    | dk_log2_index_bytes  | 6          |
| uint8_t    | dk_kind              | 2          |
| uint32_t   | dk_version           | 0          |
| Py_ssize_t | dk_usable            | 27         |
| Py_ssize_t | dk_nentries          | 2          |
| char[]     | dk_indices           | 0x1cbeab80 |
+------------+----------------------+------------+
|            | dk_indices_elem_size | 1          |
|            | dk_entries_elem_size | 16         |
|            | dk_kind              | SPLIT      |
|            | dk_size              | 64         |
|            | dk_index_bytes       | 64         |
+------------+----------------------+------------+

      +------------+      +------------+      +------------+      +------------+
      |  int8_t[]  |      |  int8_t[]  |      |  int8_t[]  |      |  int8_t[]  |
      | dk_indices |      | dk_indices |      | dk_indices |      | dk_indices |
+----++------------++----++------------++----++------------++----++------------+
| n  || ix         || n  || ix         || n  || ix         || n  || ix         |
+----++------------++----++------------++----++------------++----++------------+
| 0  || EMPTY      || 16 || EMPTY      || 32 || EMPTY      || 48 || EMPTY      |
| 1  || EMPTY      || 17 || EMPTY      || 33 || EMPTY      || 49 || EMPTY      |
| 2  || EMPTY      || 18 || EMPTY      || 34 || EMPTY      || 50 || EMPTY      |
| 3  || EMPTY      || 19 || EMPTY      || 35 || 1          || 51 || EMPTY      |
| 4  || EMPTY      || 20 || EMPTY      || 36 || EMPTY      || 52 || EMPTY      |
| 5  || EMPTY      || 21 || EMPTY      || 37 || EMPTY      || 53 || EMPTY      |
| 6  || EMPTY      || 22 || EMPTY      || 38 || EMPTY      || 54 || EMPTY      |
| 7  || EMPTY      || 23 || EMPTY      || 39 || EMPTY      || 55 || EMPTY      |
| 8  || EMPTY      || 24 || EMPTY      || 40 || EMPTY      || 56 || EMPTY      |
| 9  || EMPTY      || 25 || EMPTY      || 41 || EMPTY      || 57 || EMPTY      |
| 10 || 0          || 26 || EMPTY      || 42 || EMPTY      || 58 || EMPTY      |
| 11 || EMPTY      || 27 || EMPTY      || 43 || EMPTY      || 59 || EMPTY      |
| 12 || EMPTY      || 28 || EMPTY      || 44 || EMPTY      || 60 || EMPTY      |
| 13 || EMPTY      || 29 || EMPTY      || 45 || EMPTY      || 61 || EMPTY      |
| 14 || EMPTY      || 30 || EMPTY      || 46 || EMPTY      || 62 || EMPTY      |
| 15 || EMPTY      || 31 || EMPTY      || 47 || EMPTY      || 63 || EMPTY      |
+----++------------++----++------------++----++------------++----++------------+

     +---------------------------------+
     | PyDictUnicodeEntry[] dk_entries |
+---++----------------+----------------++---------+-----------+---------------------+
| n ||     me_key     |    me_value    || *me_key | *me_value |    hash_from_key    |
+---++----------------+----------------++---------+-----------+---------------------+
| 0 ||    0xae82f0    |      NULL      ||    a    |           | -0x47525e193ff108b6 |
| 1 ||    0xae8320    |      NULL      ||    b    |           | -0x2011fa0c1e3b8e1d |
+---++----------------+----------------++---------+-----------+---------------------+

+----------------------------------------+
|        PyDictValues *ma_values         |
+------------+----------+----------------+
| type       | field    | value          |
+------------+----------+----------------+
| uint8_t    | capacity | 29             |
| uint8_t    | size     | 2              |
| uint8_t    | embedded | 1              |
| uint8_t    | valid    | 1              |
| PyObject * | values   | 0x77bcf2e8b788 |
+------------+----------+----------------+

     +------------------+
     | PyObject *values |
+---++------------------++------+
| n ||       ptr        || *ptr |
+---++------------------++------+
| 0 ||     0xad7e70     ||  1   |
| 1 ||     0xad7e90     ||  2   |
+---++------------------++------+

```
<!-- docsub: end #code -->

In `ma_values`, `capacity` is larger than `size`: the block can hold
more values than are currently in use. `values` has one address per
used slot, and `_info_values_values` has the dereferenced values (`1`
and `2` for `MyClass(1, 2)`). The `dk_entries` table shows
`me_value = NULL` because split entries do not store values — this is
not a bug, it is how `SPLIT` mode works.

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples.tmpl -->
## See also

- [Index](../index.md) — documentation index.
- [Legend](../legend.md) — C types, column names, and `_info_*` metadata.
- [README](../../../README.md) — project overview.
<!-- docsub: end -->
