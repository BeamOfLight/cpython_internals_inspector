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
ptr: 0x757be929acc0
repr: {1: 1}

+--------------------------------------------------------------+
|                     PyDictObject *object                     |
+-----------------+--------------------+------+----------------+
| field           | type               | size | value          |
+-----------------+--------------------+------+----------------+
| ma_used         | Py_ssize_t         | 8    | 1              |
| _ma_watcher_tag | uint64_t           | 8    | 0              |
| ma_keys         | PyDictKeysObject * | 8    | 0x757be8a532d0 |
| ma_values       | PyDictValues *     | 8    | NULL           |
+-----------------+--------------------+------+----------------+
| total           |                    | 32   |                |
+-----------------+--------------------+------+----------------+

+-----------------------------------------------------------+
|                 PyDictKeysObject *ma_keys                 |
+----------------------+------------+------+----------------+
| field                | type       | size | value          |
+----------------------+------------+------+----------------+
| dk_refcnt            | Py_ssize_t | 8    | 1              |
| dk_log2_size         | uint8_t    | 1    | 3              |
| dk_log2_index_bytes  | uint8_t    | 1    | 3              |
| dk_kind              | uint8_t    | 1    | 0              |
| dk_version           | uint32_t   | 4    | 0              |
| dk_usable            | Py_ssize_t | 8    | 4              |
| dk_nentries          | Py_ssize_t | 8    | 1              |
| dk_indices           | char[]     | 32   | 0x757be8a532f0 |
+----------------------+------------+------+----------------+
| dk_indices_elem_size |            |      | 1              |
| dk_kind              |            |      | GENERAL        |
| dk_size              |            |      | 8              |
| dk_index_bytes       |            |      | 8              |
+----------------------+------------+------+----------------+
| total                |            | 63   |                |
+----------------------+------------+------+----------------+

+------------------------------+
|        PyDictKeyEntry        |
+----------+------------+------+
| field    | type       | size |
+----------+------------+------+
| me_hash  | Py_hash_t  | 8    |
| me_key   | PyObject * | 8    |
| me_value | PyObject * | 8    |
+----------+------------+------+
| total    |            | 24   |
+----------+------------+------+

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

     +-------------------------------+
     |  PyDictKeyEntry[] dk_entries  |
+---++---------+----------+----------++---------+-----------+
| n || me_hash |  me_key  | me_value || *me_key | *me_value |
+---++---------+----------+----------++---------+-----------+
| 0 ||   0x1   | 0xad7e70 | 0xad7e70 ||    1    |     1     |
+---++---------+----------+----------++---------+-----------+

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
ptr: 0x7e7778c267c0
repr: {'a': 1}

+--------------------------------------------------------------+
|                     PyDictObject *object                     |
+-----------------+--------------------+------+----------------+
| field           | type               | size | value          |
+-----------------+--------------------+------+----------------+
| ma_used         | Py_ssize_t         | 8    | 1              |
| _ma_watcher_tag | uint64_t           | 8    | 0              |
| ma_keys         | PyDictKeysObject * | 8    | 0x7e7777f379b0 |
| ma_values       | PyDictValues *     | 8    | NULL           |
+-----------------+--------------------+------+----------------+
| total           |                    | 32   |                |
+-----------------+--------------------+------+----------------+

+-----------------------------------------------------------+
|                 PyDictKeysObject *ma_keys                 |
+----------------------+------------+------+----------------+
| field                | type       | size | value          |
+----------------------+------------+------+----------------+
| dk_refcnt            | Py_ssize_t | 8    | 1              |
| dk_log2_size         | uint8_t    | 1    | 3              |
| dk_log2_index_bytes  | uint8_t    | 1    | 3              |
| dk_kind              | uint8_t    | 1    | 1              |
| dk_version           | uint32_t   | 4    | 0              |
| dk_usable            | Py_ssize_t | 8    | 4              |
| dk_nentries          | Py_ssize_t | 8    | 1              |
| dk_indices           | char[]     | 24   | 0x7e7777f379d0 |
+----------------------+------------+------+----------------+
| dk_indices_elem_size |            |      | 1              |
| dk_kind              |            |      | UNICODE        |
| dk_size              |            |      | 8              |
| dk_index_bytes       |            |      | 8              |
+----------------------+------------+------+----------------+
| total                |            | 55   |                |
+----------------------+------------+------+----------------+

+------------------------------+
|      PyDictUnicodeEntry      |
+----------+------------+------+
| field    | type       | size |
+----------+------------+------+
| me_key   | PyObject * | 8    |
| me_value | PyObject * | 8    |
+----------+------------+------+
| total    |            | 16   |
+----------+------------+------+

     +------------+
     |  int8_t[]  |
     | dk_indices |
+---++------------+
| n || ix         |
+---++------------+
| 0 || 0          |
| 1 || EMPTY      |
| 2 || EMPTY      |
| 3 || EMPTY      |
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
| 0 ||    0xae82f0    |    0xad7e70    ||    a    |     1     | 0x46d9605cc5219af0 |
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
ptr: 0x7f6eb6c9acc0
repr: {'a': 1, 'b': 2}

+--------------------------------------------------------------+
|                     PyDictObject *object                     |
+-----------------+--------------------+------+----------------+
| field           | type               | size | value          |
+-----------------+--------------------+------+----------------+
| ma_used         | Py_ssize_t         | 8    | 2              |
| _ma_watcher_tag | uint64_t           | 8    | 0              |
| ma_keys         | PyDictKeysObject * | 8    | 0x3f612980     |
| ma_values       | PyDictValues *     | 8    | 0x7f6eb6c8b780 |
+-----------------+--------------------+------+----------------+
| total           |                    | 32   |                |
+-----------------+--------------------+------+----------------+

+-------------------------------------------------------+
|               PyDictKeysObject *ma_keys               |
+----------------------+------------+------+------------+
| field                | type       | size | value      |
+----------------------+------------+------+------------+
| dk_refcnt            | Py_ssize_t | 8    | 2          |
| dk_log2_size         | uint8_t    | 1    | 6          |
| dk_log2_index_bytes  | uint8_t    | 1    | 6          |
| dk_kind              | uint8_t    | 1    | 2          |
| dk_version           | uint32_t   | 4    | 0          |
| dk_usable            | Py_ssize_t | 8    | 27         |
| dk_nentries          | Py_ssize_t | 8    | 2          |
| dk_indices           | char[]     | 96   | 0x3f6129a0 |
+----------------------+------------+------+------------+
| dk_indices_elem_size |            |      | 1          |
| dk_kind              |            |      | SPLIT      |
| dk_size              |            |      | 64         |
| dk_index_bytes       |            |      | 64         |
+----------------------+------------+------+------------+
| total                |            | 127  |            |
+----------------------+------------+------+------------+

+------------------------------+
|      PyDictUnicodeEntry      |
+----------+------------+------+
| field    | type       | size |
+----------+------------+------+
| me_key   | PyObject * | 8    |
| me_value | PyObject * | 8    |
+----------+------------+------+
| total    |            | 16   |
+----------+------------+------+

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
| 8  || EMPTY      || 24 || EMPTY      || 40 || EMPTY      || 56 || 1          |
| 9  || EMPTY      || 25 || EMPTY      || 41 || EMPTY      || 57 || EMPTY      |
| 10 || EMPTY      || 26 || EMPTY      || 42 || EMPTY      || 58 || EMPTY      |
| 11 || EMPTY      || 27 || EMPTY      || 43 || EMPTY      || 59 || EMPTY      |
| 12 || EMPTY      || 28 || EMPTY      || 44 || EMPTY      || 60 || EMPTY      |
| 13 || EMPTY      || 29 || EMPTY      || 45 || EMPTY      || 61 || 0          |
| 14 || EMPTY      || 30 || EMPTY      || 46 || EMPTY      || 62 || EMPTY      |
| 15 || EMPTY      || 31 || EMPTY      || 47 || EMPTY      || 63 || EMPTY      |
+----++------------++----++------------++----++------------++----++------------+

     +---------------------------------+
     | PyDictUnicodeEntry[] dk_entries |
+---++----------------+----------------++---------+-----------+---------------------+
| n ||     me_key     |    me_value    || *me_key | *me_value |    hash_from_key    |
+---++----------------+----------------++---------+-----------+---------------------+
| 0 ||    0xae82f0    |      NULL      ||    a    |           |  0x3781e21e3fce4e7d |
| 1 ||    0xae8320    |      NULL      ||    b    |           | -0x27748d39d1f69e08 |
+---++----------------+----------------++---------+-----------+---------------------+

+-----------------------------------------------+
|            PyDictValues *ma_values            |
+----------+------------+------+----------------+
| field    | type       | size | value          |
+----------+------------+------+----------------+
| capacity | uint8_t    | 1    | 29             |
| size     | uint8_t    | 1    | 2              |
| embedded | uint8_t    | 1    | 1              |
| valid    | uint8_t    | 1    | 1              |
| values   | PyObject * | 0    | 0x7f6eb6c8b788 |
+----------+------------+------+----------------+
| total    |            | 4    |                |
+----------+------------+------+----------------+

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
