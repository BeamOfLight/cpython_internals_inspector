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
From: {'a', 'c', 'b'}
To:   {'d', 'a', 'c', 'b'}

Values changed:
  _info_values_smalltable[1]                             NULL => d
  _info_values_table[1]                                  NULL => d
  fill                                                      3 => 4
  smalltable[1].hash                                      0x0 => 0x17fcc2741b29e4bf
  smalltable[1].key                                      NULL => 11436928
  table[1].hash                                           0x0 => 0x17fcc2741b29e4bf
  table[1].key                                           NULL => 11436928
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
ptr: 0x7ca3262119a0
repr: {'d', 'a', 'c', 'b'}

+--------------------------------------------------+
|               PySetObject *object                |
+-------------+------------+------+----------------+
| field       | type       | size | value          |
+-------------+------------+------+----------------+
| fill        | Py_ssize_t | 8    | 4              |
| used        | Py_ssize_t | 8    | 4              |
| mask        | Py_ssize_t | 8    | 0x7            |
| hash        | Py_hash_t  | 8    | -0x1           |
| finger      | Py_ssize_t | 8    | 0              |
| table       | setentry * | 8    | 0x7ca3262119e0 |
| smalltable  | setentry[] | 128  | 0x7ca3262119e0 |
| weakreflist | PyObject * | 8    | NULL           |
+-------------+------------+------+----------------+
| total       |            | 184  |                |
+-------------+------------+------+----------------+

+---------------------------+
|          setentry         |
+-------+------------+------+
| field | type       | size |
+-------+------------+------+
| hash  | Py_hash_t  | 8    |
| key   | PyObject * | 8    |
+-------+------------+------+
| total |            | 16   |
+-------+------------+------+

     +--------------------------------+
     |      setentry *smalltable      |
+---++---------------------+----------++------+
| n || hash                | key      || *key |
+---++---------------------+----------++------+
| 0 || 0x0                 | NULL     ||      |
| 1 || 0x17fcc2741b29e4bf  | 0xae8380 ||  d   |
| 2 || 0x580621fcc5246e2a  | 0xae82f0 ||  a   |
| 3 || 0x0                 | NULL     ||      |
| 4 || 0x356a4327e7f945e4  | 0xae8350 ||  c   |
| 5 || 0x0                 | NULL     ||      |
| 6 || 0x0                 | NULL     ||      |
| 7 || -0x610803d89964fb49 | 0xae8320 ||  b   |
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
From: {'d', 'a', 'c', 'b'}
To:   {'a', 'c', 'b'}

Values changed:
  _info_values_smalltable[1]                                d => NULL
  _info_values_table[1]                                     d => NULL
  finger                                                    0 => 2
  smalltable[1].hash                       0x17fcc2741b29e4bf => 0xffffffffffffffff
  smalltable[1].key                                  11436928 => NULL
  table[1].hash                            0x17fcc2741b29e4bf => 0xffffffffffffffff
  table[1].key                                       11436928 => NULL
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
From: {'a', 'c', 'b'}
To:   set()

Values changed:
  _info_values_smalltable[2]                                a => NULL
  _info_values_smalltable[4]                                c => NULL
  _info_values_smalltable[7]                                b => NULL
  _info_values_table[2]                                     a => NULL
  _info_values_table[4]                                     c => NULL
  _info_values_table[7]                                     b => NULL
  fill                                                      4 => 0
  smalltable[1].hash                       0xffffffffffffffff => 0x0
  smalltable[2].hash                       0x580621fcc5246e2a => 0x0
  smalltable[2].key                                  11436784 => NULL
  smalltable[4].hash                       0x356a4327e7f945e4 => 0x0
  smalltable[4].key                                  11436880 => NULL
  smalltable[7].hash                       0x9ef7fc27669b04b7 => 0x0
  smalltable[7].key                                  11436832 => NULL
  table[1].hash                            0xffffffffffffffff => 0x0
  table[2].hash                            0x580621fcc5246e2a => 0x0
  table[2].key                                       11436784 => NULL
  table[4].hash                            0x356a4327e7f945e4 => 0x0
  table[4].key                                       11436880 => NULL
  table[7].hash                            0x9ef7fc27669b04b7 => 0x0
  table[7].key                                       11436832 => NULL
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
