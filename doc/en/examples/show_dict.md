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
ptr: 0x76aa99d9ec80
repr: {1: 1}

+----------------------------------------------------------------------------------+
|                               PyDictObject *object                               |
+--------------------+-----------+----------------+--------------------------------+
| type               | field     | value          | comment                        |
+--------------------+-----------+----------------+--------------------------------+
| Py_ssize_t         | ma_used   | 1              | Number of items in the         |
|                    |           |                | dictionary.                    |
| PyDictKeysObject * | ma_keys   | 0x76aa98b01070 | Shared keys/indices/entries    |
|                    |           |                | table.                         |
| PyDictValues *     | ma_values | NULL           | Per-instance values for split  |
|                    |           |                | dicts, NULL for combined.      |
+--------------------+-----------+----------------+--------------------------------+

+-------------------------------------------------------------------------------------+
|                              PyDictKeysObject *ma_keys                              |
+------------+----------------------+----------------+--------------------------------+
| type       | field                | value          | comment                        |
+------------+----------------------+----------------+--------------------------------+
| Py_ssize_t | dk_refcnt            | 1              | How many dicts currently share |
|            |                      |                | this keys object.              |
| uint8_t    | dk_log2_size         | 3              | Logarithmic size of the hash   |
|            |                      |                | table (dk_indices).            |
| uint8_t    | dk_log2_index_bytes  | 3              | Logarithmic size of the hash   |
|            |                      |                | table (dk_indices) by bytes.   |
| uint8_t    | dk_kind              | 0              | Kind of keys: 0 / 1 / 2        |
| uint32_t   | dk_version           | 0              | Version number. Reset to 0 by  |
|            |                      |                | any modification to keys.      |
| Py_ssize_t | dk_usable            | 4              | Number of usable entries in    |
|            |                      |                | dk_entries.                    |
| Py_ssize_t | dk_nentries          | 1              | Number of used entries in      |
|            |                      |                | dk_entries.                    |
| char[]     | dk_indices           | 0x76aa98b01090 | Actual hash table of dk_size   |
|            |                      |                | entries. It holds indices in   |
|            |                      |                | dk_entries, or DKIX_EMPTY(-1)  |
|            |                      |                | or DKIX_DUMMY(-2).             |
|            |                      |                | PyDictKeyEntry or              |
|            |                      |                | PyDictUnicodeEntry             |
|            |                      |                | dk_entries[] array follows     |
+------------+----------------------+----------------+--------------------------------+
|            | dk_indices_elem_size | 1              | Size of an element in bytes    |
|            |                      |                | within the dk_indices array    |
|            | dk_entries_elem_size | 24             | Size of an element in bytes    |
|            |                      |                | within the dk_entries array    |
|            | dk_kind              | GENERAL        | Text version of dk_kind:       |
|            |                      |                | GENERAL / UNICODE / SPLIT      |
|            | dk_size              | 8              | 1 << dk_log2_size              |
|            | dk_index_bytes       | 8              | 1 << dk_log2_index_bytes       |
+------------+----------------------+----------------+--------------------------------+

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
ptr: 0x7b6f11322800
repr: {'a': 1}

+----------------------------------------------------------------------------------+
|                               PyDictObject *object                               |
+--------------------+-----------+----------------+--------------------------------+
| type               | field     | value          | comment                        |
+--------------------+-----------+----------------+--------------------------------+
| Py_ssize_t         | ma_used   | 1              | Number of items in the         |
|                    |           |                | dictionary.                    |
| PyDictKeysObject * | ma_keys   | 0x7b6f1022d030 | Shared keys/indices/entries    |
|                    |           |                | table.                         |
| PyDictValues *     | ma_values | NULL           | Per-instance values for split  |
|                    |           |                | dicts, NULL for combined.      |
+--------------------+-----------+----------------+--------------------------------+

+-------------------------------------------------------------------------------------+
|                              PyDictKeysObject *ma_keys                              |
+------------+----------------------+----------------+--------------------------------+
| type       | field                | value          | comment                        |
+------------+----------------------+----------------+--------------------------------+
| Py_ssize_t | dk_refcnt            | 1              | How many dicts currently share |
|            |                      |                | this keys object.              |
| uint8_t    | dk_log2_size         | 3              | Logarithmic size of the hash   |
|            |                      |                | table (dk_indices).            |
| uint8_t    | dk_log2_index_bytes  | 3              | Logarithmic size of the hash   |
|            |                      |                | table (dk_indices) by bytes.   |
| uint8_t    | dk_kind              | 1              | Kind of keys: 0 / 1 / 2        |
| uint32_t   | dk_version           | 0              | Version number. Reset to 0 by  |
|            |                      |                | any modification to keys.      |
| Py_ssize_t | dk_usable            | 4              | Number of usable entries in    |
|            |                      |                | dk_entries.                    |
| Py_ssize_t | dk_nentries          | 1              | Number of used entries in      |
|            |                      |                | dk_entries.                    |
| char[]     | dk_indices           | 0x7b6f1022d050 | Actual hash table of dk_size   |
|            |                      |                | entries. It holds indices in   |
|            |                      |                | dk_entries, or DKIX_EMPTY(-1)  |
|            |                      |                | or DKIX_DUMMY(-2).             |
|            |                      |                | PyDictKeyEntry or              |
|            |                      |                | PyDictUnicodeEntry             |
|            |                      |                | dk_entries[] array follows     |
+------------+----------------------+----------------+--------------------------------+
|            | dk_indices_elem_size | 1              | Size of an element in bytes    |
|            |                      |                | within the dk_indices array    |
|            | dk_entries_elem_size | 16             | Size of an element in bytes    |
|            |                      |                | within the dk_entries array    |
|            | dk_kind              | UNICODE        | Text version of dk_kind:       |
|            |                      |                | GENERAL / UNICODE / SPLIT      |
|            | dk_size              | 8              | 1 << dk_log2_size              |
|            | dk_index_bytes       | 8              | 1 << dk_log2_index_bytes       |
+------------+----------------------+----------------+--------------------------------+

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

     +---------------------------------+
     | PyDictUnicodeEntry[] dk_entries |
+---++----------------+----------------++---------+-----------+---------------------+
| n ||     me_key     |    me_value    || *me_key | *me_value |    hash_from_key    |
+---++----------------+----------------++---------+-----------+---------------------+
| 0 ||    0xae82f0    |    0xad7e70    ||    a    |     1     | -0x4bc3bf511bd25de7 |
+---++----------------+----------------++---------+-----------+---------------------+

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
ptr: 0x7a7d3229acc0
repr: {'a': 1, 'b': 2}

+----------------------------------------------------------------------------------+
|                               PyDictObject *object                               |
+--------------------+-----------+----------------+--------------------------------+
| type               | field     | value          | comment                        |
+--------------------+-----------+----------------+--------------------------------+
| Py_ssize_t         | ma_used   | 2              | Number of items in the         |
|                    |           |                | dictionary.                    |
| PyDictKeysObject * | ma_keys   | 0x7cf9d20      | Shared keys/indices/entries    |
|                    |           |                | table.                         |
| PyDictValues *     | ma_values | 0x7a7d3228b780 | Per-instance values for split  |
|                    |           |                | dicts, NULL for combined.      |
+--------------------+-----------+----------------+--------------------------------+

+--------------------------------------------------------------------------------+
|                           PyDictKeysObject *ma_keys                            |
+------------+----------------------+-----------+--------------------------------+
| type       | field                | value     | comment                        |
+------------+----------------------+-----------+--------------------------------+
| Py_ssize_t | dk_refcnt            | 2         | How many dicts currently share |
|            |                      |           | this keys object.              |
| uint8_t    | dk_log2_size         | 6         | Logarithmic size of the hash   |
|            |                      |           | table (dk_indices).            |
| uint8_t    | dk_log2_index_bytes  | 6         | Logarithmic size of the hash   |
|            |                      |           | table (dk_indices) by bytes.   |
| uint8_t    | dk_kind              | 2         | Kind of keys: 0 / 1 / 2        |
| uint32_t   | dk_version           | 0         | Version number. Reset to 0 by  |
|            |                      |           | any modification to keys.      |
| Py_ssize_t | dk_usable            | 27        | Number of usable entries in    |
|            |                      |           | dk_entries.                    |
| Py_ssize_t | dk_nentries          | 2         | Number of used entries in      |
|            |                      |           | dk_entries.                    |
| char[]     | dk_indices           | 0x7cf9d40 | Actual hash table of dk_size   |
|            |                      |           | entries. It holds indices in   |
|            |                      |           | dk_entries, or DKIX_EMPTY(-1)  |
|            |                      |           | or DKIX_DUMMY(-2).             |
|            |                      |           | PyDictKeyEntry or              |
|            |                      |           | PyDictUnicodeEntry             |
|            |                      |           | dk_entries[] array follows     |
+------------+----------------------+-----------+--------------------------------+
|            | dk_indices_elem_size | 1         | Size of an element in bytes    |
|            |                      |           | within the dk_indices array    |
|            | dk_entries_elem_size | 16        | Size of an element in bytes    |
|            |                      |           | within the dk_entries array    |
|            | dk_kind              | SPLIT     | Text version of dk_kind:       |
|            |                      |           | GENERAL / UNICODE / SPLIT      |
|            | dk_size              | 64        | 1 << dk_log2_size              |
|            | dk_index_bytes       | 64        | 1 << dk_log2_index_bytes       |
+------------+----------------------+-----------+--------------------------------+

      +------------+      +------------+      +------------+      +------------+
      |  int8_t[]  |      |  int8_t[]  |      |  int8_t[]  |      |  int8_t[]  |
      | dk_indices |      | dk_indices |      | dk_indices |      | dk_indices |
+----++------------++----++------------++----++------------++----++------------+
| n  || ix         || n  || ix         || n  || ix         || n  || ix         |
+----++------------++----++------------++----++------------++----++------------+
| 0  || EMPTY      || 16 || EMPTY      || 32 || EMPTY      || 48 || EMPTY      |
| 1  || EMPTY      || 17 || EMPTY      || 33 || EMPTY      || 49 || EMPTY      |
| 2  || EMPTY      || 18 || EMPTY      || 34 || EMPTY      || 50 || EMPTY      |
| 3  || EMPTY      || 19 || EMPTY      || 35 || EMPTY      || 51 || EMPTY      |
| 4  || EMPTY      || 20 || EMPTY      || 36 || EMPTY      || 52 || EMPTY      |
| 5  || EMPTY      || 21 || EMPTY      || 37 || EMPTY      || 53 || EMPTY      |
| 6  || EMPTY      || 22 || EMPTY      || 38 || EMPTY      || 54 || EMPTY      |
| 7  || EMPTY      || 23 || EMPTY      || 39 || EMPTY      || 55 || EMPTY      |
| 8  || EMPTY      || 24 || EMPTY      || 40 || EMPTY      || 56 || 0          |
| 9  || EMPTY      || 25 || EMPTY      || 41 || EMPTY      || 57 || EMPTY      |
| 10 || EMPTY      || 26 || 1          || 42 || EMPTY      || 58 || EMPTY      |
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
| 0 ||    0xae82f0    |      NULL      ||    a    |           | -0x278b462a135b4848 |
| 1 ||    0xae8320    |      NULL      ||    b    |           |  -0xddbd69124bcb8a6 |
+---++----------------+----------------++---------+-----------+---------------------+

+-----------------------------------------------------------------------------------+
|                              PyDictValues *ma_values                              |
+------------+----------+----------------+------------------------------------------+
| type       | field    | value          | comment                                  |
+------------+----------+----------------+------------------------------------------+
| uint8_t    | capacity | 29             | Maximum number of values this array can  |
|            |          |                | hold.                                    |
| uint8_t    | size     | 2              | Number of values actually in use (<=     |
|            |          |                | capacity).                               |
| uint8_t    | embedded | 1              | 1 if values[] is inline in this block, 0 |
|            |          |                | if separate.                             |
| uint8_t    | valid    | 1              | 1 if the values array is in a consistent |
|            |          |                | state.                                   |
| PyObject * | values   | 0x7a7d3228b788 | Flexible array of value pointers         |
|            |          |                | (values[0..size-1]).                     |
+------------+----------+----------------+------------------------------------------+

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
