[English](probing.md) | [Русский](../../../ru/examples/track_dict/probing.md)

# DictTracker examples

## 1. Preparing dict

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

## 2. Searching for a key that is not in the dictionary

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

## 3. Searching for a key that exists in the dictionary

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

## 4. Multiple probing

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
<!-- docsub: include templates/static/en/see_also_examples.tmpl -->
## See also

- [Index](../index.md) — documentation index.
- [README](../../../README.md) — project overview.
<!-- docsub: end -->
