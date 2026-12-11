[English](legend.md) | [Русский](../ru/legend.md)

# Legend

This page explains the notation used in every report produced by
`cpython_internals_inspector`: C types and their sizes, column names in
tables, and the difference between real struct fields and `_info_*`
metadata added by the inspector.

## C types and sizes

Sizes are for 64-bit platforms. On 32-bit platforms `Py_ssize_t`,
`Py_hash_t`, `uintptr_t`, and pointers are 4 bytes instead of 8.

| C type          | Size (64-bit) | Meaning |
|-----------------|:-------------:|---------|
| `Py_ssize_t`    | 8 | Signed integer used for sizes, counts, and lengths. |
| `Py_hash_t`     | 8 | Signed integer used for hash values. `-1` is reserved as an error marker. |
| `PyObject *`    | 8 | Pointer to a Python object. `NULL` means "no object". |
| `uint8_t`       | 1 | Unsigned 8-bit integer (0–255). |
| `uint16_t`      | 2 | Unsigned 16-bit integer. |
| `uint32_t`      | 4 | Unsigned 32-bit integer. |
| `uintptr_t`     | 8 | Unsigned integer large enough to hold a pointer. |
| `digit`         | 2 or 4 | One "digit" of a `PyLongObject`. 4 bytes with 30 bits per digit, 2 bytes with 15 bits per digit. |
| `setentry`      | 16 | One slot of a set's hash table: `{PyObject *key; Py_hash_t hash;}`. |
| `PyDictKeyEntry` | 24 | One entry of a general dict: `{Py_hash_t me_hash; PyObject *me_key; PyObject *me_value;}`. |
| `PyDictUnicodeEntry` | 16 | One entry of a unicode dict: `{PyObject *me_key; PyObject *me_value;}`. No `me_hash` — the hash is cached inside the `str` object. |

## Column names in tables

Some tables show two columns for the same data: the raw pointer and the
value it points to.

| Column | Meaning |
|--------|---------|
| `type` | C type of the field (e.g. `Py_ssize_t`, `setentry *`, `char[]`). |
| `field` | Name of the field in the C struct (e.g. `fill`, `dk_nentries`). |
| `value` | Value of the field. For pointers, the address in hex or `NULL`. |
| `comment` | Human-readable explanation of the field. |
| `n` | Index of the slot in the array. |
| `key` | **Address** of an object (`setentry.key`), in hex or `NULL`. |
| `*key` | **Value** at that address (dereferenced pointer), i.e. the object itself. |
| `ptr` | Address of an object (`ob_item[i]`), in hex or `NULL`. |
| `*ptr` | Value at that address (dereferenced pointer). |
| `hash` | Hash value of a key. May be negative. |
| `me_key` | Address of the key in a dict entry. |
| `me_value` | Address of the value in a dict entry. |
| `*me_key` | Value of the key (dereferenced `me_key`). |
| `*me_value` | Value of the value (dereferenced `me_value`). |
| `digit` | One digit of a `PyLongObject` in base `2**PyLong_SHIFT`. |

The `*` prefix always means "dereferenced": `key` is where the object
lives, `*key` is what lives there.

## `_info_*` fields

Fields starting with `_info_` are **not** real fields of the CPython
struct. They are added by the inspector for readability and are computed
from the real fields at the moment `get_structure()` is called.

| Prefix | Meaning |
|--------|---------|
| `_info_ptr_<field>` | Address of the struct field `<field>`. |
| `_info_type_<field>` | C type name of the field `<field>` (e.g. `"Py_ssize_t"`). |
| `_info_<field>` | Precomputed or derived value (e.g. `_info_dk_kind` is the string name of `dk_kind`, `_info_layout` is the layout marker for `int`). |
| `_info_values_<array>` | Parallel list of real values for an array that stores addresses (e.g. `_info_values_dk_entries`, `_info_values_ob_item`). Same length as the array itself; `None` for empty slots. |
| `_info_repr` | `repr(obj)` at the moment of the snapshot. |
| `_info_ptr` | Address of `obj` itself. |
| `_info_type` | C type name of `obj` (e.g. `"PyDictObject *"`). |
| `_info_type_py` | Python type name of `obj` (e.g. `"dict"`). |

The general rule: a field **without** the `_info_` prefix is a real field
of the CPython struct. A field **with** the prefix is metadata.

## System values

Some values in arrays are not addresses but markers.

| Value | Meaning |
|-------|---------|
| `EMPTY` | Slot was never used. `DKIX_EMPTY` (`-1`) in `dk_indices`. Probing stops here: the key is not in the dict. |
| `DUMMY` | Slot was used and then deleted. `DKIX_DUMMY` (`-2`) in `dk_indices`. Probing continues past it. |
| `NULL` | Empty pointer. For a set slot, `key == NULL` means the slot is empty; `key == _PySet_Dummy` means deleted. |
| `None` | Python `None`. In `_info_values_*`, `None` means the slot has no value (empty or deleted). |

## What is in the struct and what is added

For every type, the inspector reports both real struct fields and
metadata. For example, for `dict`:

- **Real fields**: `ma_used`, `ma_keys`, `ma_values`; inside `ma_keys`:
  `dk_refcnt`, `dk_log2_size`, `dk_log2_index_bytes`, `dk_kind`,
  `dk_version`, `dk_usable`, `dk_nentries`, `dk_indices`, `dk_entries`.
- **Metadata**: `_info_ptr_ma_keys`, `_info_type_ma_keys`,
  `_info_dk_kind`, `_info_dk_indices`, `_info_values_dk_entries`, and
  the common `_info_repr`, `_info_ptr`, `_info_type`, `_info_type_py`.

When you compare two snapshots with `compare()` or a tracker, changes in
real fields and changes in `_info_*` metadata are both shown. If you only
care about real fields, use `show_info=False` (the default): it hides
`_info_*`-only changes. `_info_repr` is always shown in the `From:`/`To:`
header, because it is the most important metadata.

## How real struct fields are separated from metadata

In tables that show an array of structs, the columns are split into
**three groups** by **double vertical bars** `||`. The `||` marks the
boundary between groups, so with three groups there are two `||`
separators: `... || ... || ...`.

For a general dict (`PyDictKeyEntry`):

```
     +-----------------------------+
     | PyDictKeyEntry[] dk_entries |
+---++------+----------+-----------++---------+-----------+
| n || hash |  me_key  |  me_value || *me_key | *me_value |
+---++------+----------+-----------++---------+-----------+
```

The three groups are:

- **`n`** — metadata: a row number added for readability. It is not a
  field of `PyDictKeyEntry`.
- **`hash`, `me_key`, `me_value`** — real fields of `PyDictKeyEntry`.
- **`*me_key`, `*me_value`** — metadata: dereferenced values of
  `me_key` and `me_value`.

For a unicode dict (`PyDictUnicodeEntry`):

```
     +---------------------------------+
     | PyDictUnicodeEntry[] dk_entries |
+---++----------------+----------------++---------+-----------+---------------------+
| n ||     me_key     |    me_value    || *me_key | *me_value |    hash_from_key    |
+---++----------------+----------------++---------+-----------+---------------------+
```

The three groups are:

- **`n`** — metadata: a row number added for readability.
- **`me_key`, `me_value`** — real fields of `PyDictUnicodeEntry`. There
  is no `hash` field: the hash is cached inside the `str` object.
- **`*me_key`, `*me_value`, `hash_from_key`** — metadata. `*me_key` and
  `*me_value` are dereferenced values; `hash_from_key` is `hash(me_key)`
  computed on the fly, because `PyDictUnicodeEntry` does not store the
  hash.

The same three-group split is used in other array tables: the first
group (`n`) is metadata, the middle group is the struct, the last group
is metadata. If a table has no `||`, it shows only struct fields (or
only metadata), and the column names follow the rules in the previous
section.


## Metadata rows in `type`/`field`/`value`/`comment` tables

Tables that show a single struct (not an array) have columns
`type`, `field`, `value`, `comment`. In these tables, real struct fields
and metadata are separated by a **horizontal rule** (a `+----+` line)
inside the table body. Rows above the rule are real fields; rows below
the rule are metadata.

For `PyDictKeysObject` (`ma_keys`):

```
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
| char[]     | dk_indices           | 0x7140fa4b9050 | Actual hash table of dk_size   |
|            |                      |                | entries. It holds indices in   |
|            |                      |                | dk_entries, or DKIX_EMPTY(-1)  |
|            |                      |                | or DKIX_DUMMY(-2).             |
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
```

Rows above the rule — real fields of `PyDictKeysObject`:

- `dk_refcnt`, `dk_log2_size`, `dk_log2_index_bytes`, `dk_kind`,
  `dk_version`, `dk_usable`, `dk_nentries`, `dk_indices`.

Rows below the rule — metadata:

- `dk_indices_elem_size` — size in bytes of one element of `dk_indices`.
- `dk_entries_elem_size` — size in bytes of one entry of `dk_entries`.
- `dk_kind` (string form) — text version of the numeric `dk_kind`
  above: `GENERAL`, `UNICODE`, or `SPLIT`.
- `dk_size` — `1 << dk_log2_size`, the number of slots in `dk_indices`.
- `dk_index_bytes` — `1 << dk_log2_index_bytes`, the size of the whole
  `dk_indices` array in bytes.

Metadata rows have no C type (the `type` column is empty), because they
are not struct fields. They are computed by the inspector and printed
below the rule to keep them close to the fields they describe, without
mixing them into the struct. `dk_kind` appears twice on purpose: above
the rule as the raw `uint8_t` value (`0`, `1`, `2`), below the rule as
the human-readable name (`GENERAL`, `UNICODE`, `SPLIT`).

The rule is drawn only when metadata rows are present. If a struct has
no metadata, the table ends after the last real field.


## See also

- [API](api.md) — functions and trackers.
- [Supported types](supported_types.md) — type matrix and per-type fields.
