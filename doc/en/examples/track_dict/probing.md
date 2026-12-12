[English](probing.md) | [Русский](../../../ru/examples/track_dict/probing.md)

# DictTracker probing examples

When you read, set, or delete a key in a `DictTracker`, it emulates the
CPython probing algorithm and prints the probing steps before the diff.
This page shows four scenarios: a dict with one key, a lookup for a key
that is not in the dict, a lookup that finds the key on the first probe,
and a lookup that has to probe through a collision.

For the meaning of `_info_*` fields and the `||` separator in array
tables, see [Legend](../../legend.md).

## 1. Preparing dict

`DictTracker({-1: 1})` then `d.show()`. The dict has one key, `-1`, and
`dk_indices` has `0` in the slot where probing would start for `-1`.
Look at:

- `dk_kind = 0` and `dk_kind = GENERAL`: the key is an integer.
- `dk_entries[0]` has `hash = -0x2`: this is `hash(-1)`, CPython maps
  `-1` to `-2` so that `-1` stays free as an error marker.
- `dk_indices` has one non-empty slot, pointing to `dk_entries[0]`.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

d = cii.DictTracker({-1:1})
d.show()
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/0_out_py314.tmpl -->
```
type: dict
ptr: 0x6fff70e9acc0
repr: {-1: 1}

+----------------------------------------------------------------------------------+
|                               PyDictObject *object                               |
+--------------------+-----------+----------------+--------------------------------+
| type               | field     | value          | comment                        |
+--------------------+-----------+----------------+--------------------------------+
| Py_ssize_t         | ma_used   | 1              | Number of items in the         |
|                    |           |                | dictionary.                    |
| PyDictKeysObject * | ma_keys   | 0x6fff6fc71070 | Shared keys/indices/entries    |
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
| char[]     | dk_indices           | 0x6fff6fc71090 | Actual hash table of dk_size   |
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
| 1 || EMPTY      |
| 2 || EMPTY      |
| 3 || EMPTY      |
| 4 || EMPTY      |
| 5 || EMPTY      |
| 6 || 0          |
| 7 || EMPTY      |
+---++------------+

     +-----------------------------+
     | PyDictKeyEntry[] dk_entries |
+---++------+----------+-----------++---------+-----------+
| n || hash |  me_key  |  me_value || *me_key | *me_value |
+---++------+----------+-----------++---------+-----------+
| 0 || -0x2 | 0xad7e30 |  0xad7e70 ||    -1   |     1     |
+---++------+----------+-----------++---------+-----------+

```
<!-- docsub: end #code -->

## 2. Key not in the dictionary

`d[0]` — the key `0` is not in the dict. Look at:

- `hash = 0x0`, `initial i = 0`: probing starts at slot `0`.
- `ix = dk_indices[0] = -1 (EMPTY)`: the slot is empty.
- `KEY_NOT_FOUND`: probing stops at the first `EMPTY` slot, because the
  key cannot be further along the probe sequence.
- `Key was not found: 0` after the table.

When probing hits `EMPTY`, the key is guaranteed not to be in the dict.
This is why `EMPTY` stops the search while `DUMMY` does not.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/1_code_py314.tmpl -->
```python
d[0]
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/1_out_py314.tmpl -->
```
Probing for key 0
  hash = 0x0
  mask = 0x7 (dk_size = 8)
  initial i = hash & mask = 0
  initial perturb = hash & 0xffffffffffffffff = 0x0
  next_i = (5 * i + 1 + perturb) & mask

+---------------------------------------------------+
|                   Probing steps                   |
+---+---+---------+---------------------------------+
| n | i | perturb | comment                         |
+---+---+---------+---------------------------------+
| 0 | 0 | 0x0     | ix = dk_indices[0] = -1 (EMPTY) |
|   |   |         | KEY_NOT_FOUND                   |
+---+---+---------+---------------------------------+
Key was not found: 0

```
<!-- docsub: end #code -->

## 3. Key found on the first probe

`d[-1]` — the key `-1` is in the dict. Look at:

- `hash = -0x2` and `initial i = hash & mask`: probing starts at the
  slot where `-1` was inserted.
- `ix = dk_indices[N] = 0`: the slot points to `dk_entries[0]`.
- `dk_entries[0] has matching hash and key -1`: both `hash` and `key`
  match, so the key is found.
- `FOUND`: probing stops after one step.

This is the common case: the dict is kept under 2/3 full, so most
lookups find the key on the first probe.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/2_code_py314.tmpl -->
```python
d[-1]
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/2_out_py314.tmpl -->
```
Probing for key -1
  hash = -0x2
  mask = 0x7 (dk_size = 8)
  initial i = hash & mask = 6
  initial perturb = hash & 0xffffffffffffffff = 0xfffffffffffffffe
  next_i = (5 * i + 1 + perturb) & mask

+----------------------------------------------------------------+
|                         Probing steps                          |
+---+---+-----------+--------------------------------------------+
| n | i | perturb   | comment                                    |
+---+---+-----------+--------------------------------------------+
| 0 | 6 | 0xfffffff | ix = dk_indices[6] = 0                     |
|   |   | ffffffffe | dk_entries[0] has matching hash and key -1 |
|   |   |           | FOUND                                      |
+---+---+-----------+--------------------------------------------+

```
<!-- docsub: end #code -->

## 4. Collision: multiple probing

`d[-2]` — the key `-2` is not in the dict, but `hash(-2) == hash(-1)`,
so probing starts at the same slot as for `-1`. Look at:

- `step 0`: `ix = 0`, `hash matches dk_entries[0] but key differs`.
  The slot is not empty, and the hash matches, but the key is `-1`, not
  `-2`. Probing continues.
- `next perturb` and `next i` show how the next slot is computed:
  `perturb >>= PERTURB_SHIFT`, then `i = (5*i + 1 + perturb) & mask`.
- Steps 1–12: the same slot is hit again and again, because `perturb`
  keeps the low bits that map back to the same slot. `next_i` stays the
  same until `perturb` becomes small enough for the low bits to change.
- Step 13: `next_i` finally changes, and `ix = -1 (EMPTY)`, so probing
  stops with `KEY_NOT_FOUND`.
- `Key was not found: -2` after the table.

This is the worst case for probing: many steps for a key that is not in
the dict. It happens when the hash has many equal low bits and the
table is small. In a real workload this is rare, but it shows why
`PERTURB_SHIFT` matters.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/3_code_py314.tmpl -->
```python
d[-2]
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/3_out_py314.tmpl -->
```
Probing for key -2
  hash = -0x2
  mask = 0x7 (dk_size = 8)
  initial i = hash & mask = 6
  initial perturb = hash & 0xffffffffffffffff = 0xfffffffffffffffe
  next_i = (5 * i + 1 + perturb) & mask

+-------------------------------------------------------------------------+
|                              Probing steps                              |
+----+---+-----------+----------------------------------------------------+
| n  | i | perturb   | comment                                            |
+----+---+-----------+----------------------------------------------------+
| 0  | 6 | 0xfffffff | ix = dk_indices[6] = 0                             |
|    |   | ffffffffe | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0xfffffffffffffffe >> 5 =           |
|    |   |           | 0x7ffffffffffffff                                  |
|    |   |           | next_i = (5*6 + 1 + 0x7ffffffffffffff) & 0x7 = 6   |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 1  | 6 | 0x7ffffff | ix = dk_indices[6] = 0                             |
|    |   | ffffffff  | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x7ffffffffffffff >> 5 =            |
|    |   |           | 0x3fffffffffffff                                   |
|    |   |           | next_i = (5*6 + 1 + 0x3fffffffffffff) & 0x7 = 6    |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 2  | 6 | 0x3ffffff | ix = dk_indices[6] = 0                             |
|    |   | fffffff   | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x3fffffffffffff >> 5 =             |
|    |   |           | 0x1ffffffffffff                                    |
|    |   |           | next_i = (5*6 + 1 + 0x1ffffffffffff) & 0x7 = 6     |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 3  | 6 | 0x1ffffff | ix = dk_indices[6] = 0                             |
|    |   | ffffff    | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x1ffffffffffff >> 5 =              |
|    |   |           | 0xfffffffffff                                      |
|    |   |           | next_i = (5*6 + 1 + 0xfffffffffff) & 0x7 = 6       |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 4  | 6 | 0xfffffff | ix = dk_indices[6] = 0                             |
|    |   | ffff      | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0xfffffffffff >> 5 = 0x7fffffffff   |
|    |   |           | next_i = (5*6 + 1 + 0x7fffffffff) & 0x7 = 6        |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 5  | 6 | 0x7ffffff | ix = dk_indices[6] = 0                             |
|    |   | fff       | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x7fffffffff >> 5 = 0x3ffffffff     |
|    |   |           | next_i = (5*6 + 1 + 0x3ffffffff) & 0x7 = 6         |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 6  | 6 | 0x3ffffff | ix = dk_indices[6] = 0                             |
|    |   | ff        | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x3ffffffff >> 5 = 0x1fffffff       |
|    |   |           | next_i = (5*6 + 1 + 0x1fffffff) & 0x7 = 6          |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 7  | 6 | 0x1ffffff | ix = dk_indices[6] = 0                             |
|    |   | f         | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x1fffffff >> 5 = 0xffffff          |
|    |   |           | next_i = (5*6 + 1 + 0xffffff) & 0x7 = 6            |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 8  | 6 | 0xffffff  | ix = dk_indices[6] = 0                             |
|    |   |           | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0xffffff >> 5 = 0x7ffff             |
|    |   |           | next_i = (5*6 + 1 + 0x7ffff) & 0x7 = 6             |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 9  | 6 | 0x7ffff   | ix = dk_indices[6] = 0                             |
|    |   |           | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x7ffff >> 5 = 0x3fff               |
|    |   |           | next_i = (5*6 + 1 + 0x3fff) & 0x7 = 6              |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 10 | 6 | 0x3fff    | ix = dk_indices[6] = 0                             |
|    |   |           | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x3fff >> 5 = 0x1ff                 |
|    |   |           | next_i = (5*6 + 1 + 0x1ff) & 0x7 = 6               |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 11 | 6 | 0x1ff     | ix = dk_indices[6] = 0                             |
|    |   |           | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x1ff >> 5 = 0xf                    |
|    |   |           | next_i = (5*6 + 1 + 0xf) & 0x7 = 6                 |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 12 | 6 | 0xf       | ix = dk_indices[6] = 0                             |
|    |   |           | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0xf >> 5 = 0x0                      |
|    |   |           | next_i = (5*6 + 1 + 0x0) & 0x7 = 7                 |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 13 | 7 | 0x0       | ix = dk_indices[7] = -1 (EMPTY)                    |
|    |   |           | KEY_NOT_FOUND                                      |
+----+---+-----------+----------------------------------------------------+
Key was not found: -2

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples_subdir.tmpl -->
## See also

- [Index](../../index.md) — documentation index.
- [Legend](../../legend.md) — C types, column names, and `_info_*` metadata.
- [README](../../../../README.md) — project overview.
<!-- docsub: end -->
