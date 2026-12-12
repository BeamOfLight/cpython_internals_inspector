[English](track_set.md) | [Русский](../../ru/examples/track_set.md)

# SetTracker examples

`SetTracker` wraps a `set` and prints a diff of its internal structure
after each mutation. The diff uses the same format as `compare()`: a
`From:`/`To:` header with `repr`, then sections like `Values changed:`
and `Iterable item removed:`.

For the meaning of `_info_*` fields and the `||` separator in array
tables, see [Legend](../legend.md).

## 1. Add

`SetTracker(set("abc"))` then `add("d")`. Look at:

- `fill: 3 => 4`, `used: 3 => 4` — one new active slot.
- `table[N].hash` and `smalltable[N].hash` — the slot that was empty
  (`hash = 0x0`, `key = NULL`) now has a hash and a key address.
- `_info_values_table[N]` and `_info_values_smalltable[N]` — the
  dereferenced value changed from `NULL` to `d`.

`table` and `smalltable` point to the same memory for a small set, so
the diff shows changes in both: the inspector prints both arrays, even
though they alias.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

s = cii.SetTracker(set("abc"))
s.add("d")
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/0_out_py314.tmpl -->
```
From: {'c', 'b', 'a'}
To:   {'c', 'b', 'd', 'a'}

Values changed:
  _info_values_smalltable[5]                             NULL => d
  _info_values_table[5]                                  NULL => d
  fill                                                      3 => 4
  smalltable[5].hash                                      0x0 => 0xb84086da6304be69
  smalltable[5].key                                      NULL => 11436928
  table[5].hash                                           0x0 => 0xb84086da6304be69
  table[5].key                                           NULL => 11436928
  used                                                      3 => 4

```
<!-- docsub: end #code -->

## 2. Show

`tracker.show()` prints the full `inspect()` report. Look at:

- `fill = 4`, `used = 4`: four filled slots, no deletions.
- `smalltable` has `PySet_MINSIZE = 8` rows; four have a key, four are
  `NULL`.
- `hash = -0x1`: a regular `set` does not use the cached hash field.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/1_code_py314.tmpl -->
```python
s.show()
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/1_out_py314.tmpl -->
```
type: set
ptr: 0x715dcc20d9a0
repr: {'c', 'b', 'd', 'a'}

+-------------------------------------------------------------------------------------+
|                                 PySetObject *object                                 |
+------------+------------+----------------+------------------------------------------+
| type       | field      | value          | comment                                  |
+------------+------------+----------------+------------------------------------------+
| Py_ssize_t | fill       | 4              | Number of filled slots (active + dummy). |
|            |            |                | Resize is triggered when fill > mask/2.  |
| Py_ssize_t | used       | 4              | Number of active entries (len of the     |
|            |            |                | set).                                    |
| Py_ssize_t | mask       | 0x7            | Mask for table index: idx = hash & mask. |
| Py_hash_t  | hash       | -0x1           | Cached hash of the frozenset (-1 if not  |
|            |            |                | yet computed). For a regular set this    |
|            |            |                | field is not used.                       |
| Py_ssize_t | finger     | 0              | Search finger: starting index for the    |
|            |            |                | next lookup.                             |
| setentry * | table      | 0x715dcc20d9e0 | Hash table with mask+1 entries. Entries  |
|            |            |                | are setentry {key, hash}. key == NULL    |
|            |            |                | means empty slot, key == _PySet_Dummy    |
|            |            |                | means deleted slot.                      |
| setentry[] | smalltable | 0x715dcc20d9e0 | The table points to a fixed-size         |
|            |            |                | smalltable for small tables or to        |
|            |            |                | additional malloc'ed memory for bigger   |
|            |            |                | tables. The table pointer is never NULL  |
|            |            |                | which saves us from repeated runtime     |
|            |            |                | null-tests.                              |
+------------+------------+----------------+------------------------------------------+

     +--------------------------------+
     |      setentry *smalltable      |
+---++---------------------+----------++------+
| n || hash                | key      || *key |
+---++---------------------+----------++------+
| 0 || 0x0                 | NULL     ||      |
| 1 || 0x42a464dabe7bcf49  | 0xae8350 ||  c   |
| 2 || -0x4f28e1c595d4bef6 | 0xae8320 ||  b   |
| 3 || 0x0                 | NULL     ||      |
| 4 || 0x0                 | NULL     ||      |
| 5 || -0x47bf79259cfb4197 | 0xae8380 ||  d   |
| 6 || -0x73c1b4b717d67b32 | 0xae82f0 ||  a   |
| 7 || 0x0                 | NULL     ||      |
+---++---------------------+----------++------+

```
<!-- docsub: end #code -->

## 3. Pop

`pop()` removes an arbitrary element. Look at:

- `used: 4 => 3` — one active entry removed.
- `fill` does **not** change: `pop` marks the slot as `DUMMY`, it does
  not free it. That is why `fill` stays `4` while `used` drops to `3`.
- `smalltable[N].hash` and `table[N].hash` changed from a real hash to
  `0xffffffffffffffff` — this is `-1`, the `_PySet_Dummy` marker.
- `smalltable[N].key` and `table[N].key` became `NULL`.
- `_info_values_table[N]` and `_info_values_smalltable[N]` became
  `NULL`.
- `finger` changed: it is the starting index for the next lookup, and
  `pop` updates it.

A `DUMMY` slot is skipped during probing but is still counted in
`fill`. The set will resize when `fill` exceeds `mask/2`, not when
`used` does.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/2_code_py314.tmpl -->
```python
s.pop()
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/2_out_py314.tmpl -->
```
From: {'c', 'b', 'd', 'a'}
To:   {'b', 'd', 'a'}

Values changed:
  _info_values_smalltable[1]                                c => NULL
  _info_values_table[1]                                     c => NULL
  finger                                                    0 => 2
  smalltable[1].hash                       0x42a464dabe7bcf49 => 0xffffffffffffffff
  smalltable[1].key                                  11436880 => NULL
  table[1].hash                            0x42a464dabe7bcf49 => 0xffffffffffffffff
  table[1].key                                       11436880 => NULL
  used                                                      4 => 3

```
<!-- docsub: end #code -->

## 4. Clear

`clear()` removes all elements. Look at:

- `fill: 4 => 0`, `used: 3 => 0` — the set is empty.
- Every `table[N].hash` and `smalltable[N].hash` becomes `0x0`, every
  `key` becomes `NULL`. The `DUMMY` marker from the previous `pop` is
  replaced by `EMPTY` (`hash = 0x0`, `key = NULL`).
- `_info_values_table[N]` and `_info_values_smalltable[N]` become
  `NULL` for all slots.

After `clear()`, the set is in the same state as a freshly created empty
set: `fill = 0`, `used = 0`, all slots empty.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/3_code_py314.tmpl -->
```python
s.clear()
```
<!-- docsub: end #code -->

Output:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/3_out_py314.tmpl -->
```
From: {'b', 'd', 'a'}
To:   set()

Values changed:
  _info_values_smalltable[2]                                b => NULL
  _info_values_smalltable[5]                                d => NULL
  _info_values_smalltable[6]                                a => NULL
  _info_values_table[2]                                     b => NULL
  _info_values_table[5]                                     d => NULL
  _info_values_table[6]                                     a => NULL
  fill                                                      4 => 0
  smalltable[1].hash                       0xffffffffffffffff => 0x0
  smalltable[2].hash                       0xb0d71e3a6a2b410a => 0x0
  smalltable[2].key                                  11436832 => NULL
  smalltable[5].hash                       0xb84086da6304be69 => 0x0
  smalltable[5].key                                  11436928 => NULL
  smalltable[6].hash                       0x8c3e4b48e82984ce => 0x0
  smalltable[6].key                                  11436784 => NULL
  table[1].hash                            0xffffffffffffffff => 0x0
  table[2].hash                            0xb0d71e3a6a2b410a => 0x0
  table[2].key                                       11436832 => NULL
  table[5].hash                            0xb84086da6304be69 => 0x0
  table[5].key                                       11436928 => NULL
  table[6].hash                            0x8c3e4b48e82984ce => 0x0
  table[6].key                                       11436784 => NULL
  used                                                      3 => 0

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also_examples.tmpl -->
## See also

- [Index](../index.md) — documentation index.
- [Legend](../legend.md) — C types, column names, and `_info_*` metadata.
- [README](../../../README.md) — project overview.
<!-- docsub: end -->
