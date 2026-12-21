# API

[English](api.md) | [Русский](../ru/api.md)

## Overview

The package exposes four public functions and three tracker classes:

| Name | Kind | Description |
|------|------|-------------|
| `inspect(obj, *, show_comments=False)` | function | Returns a human-readable report as a string. |
| `show(obj, *, show_comments=False)` | function | Prints the report to stdout. |
| `compare(obj1, obj2)` | function | Prints the diff between two objects of the same type. |
| `get_structure(obj)` | function | Returns the raw structure as a dict. |
| `DictTracker` | class | Tracks changes to a `dict`; emulates probing for `__getitem__`, `__setitem__`, `__delitem__`. |
| `ListTracker` | class | Tracks changes to a `list`. |
| `SetTracker` | class | Tracks changes to a `set`. |

> **`inspect` vs `show` vs `compare`:** `inspect(obj)` **returns** a string
> and does not print anything. `show(obj)` **prints** the report to stdout
> and returns `None`. `compare(obj1, obj2)` **prints** the diff between two
> objects of the same type and returns `None`. Use `inspect` when you need
> the text programmatically, `show` for quick interactive inspection, and
> `compare` to see what changed between two states.
>
> Both `inspect` and `show` accept a keyword-only `show_comments` argument
> (default `True`). Pass `show_comments=False` to omit the `comment` column
> from the tables that have one. `compare` and `get_structure` do **not**
> accept `show_comments`.

## `inspect(obj, *, show_comments=False) -> str`

Return a human-readable report for a supported object.

```python
import cpython_internals_inspector as cii

cii.inspect({"a": 1, "b": 2})
cii.inspect({"a": 1, "b": 2}, show_comments=False)  # no `comment` column
```

Args:
- `obj` — the object to inspect.
- `show_comments` — keyword-only. When `True` (default), tables that have
  a `comment` column include it; when `False`, the column is omitted.
  Tables without comments (`ob_item`, `dk_indices`, `dk_entries`,
  `values`, `smalltable`/`table`) are unaffected.

Raises `TypeError` if the object type is not supported.

## `show(obj, *, show_comments=False) -> None`

Print the report to stdout. Equivalent to
`print(inspect(obj, show_comments=show_comments))`.

```python
cii.show({"a": 1, "b": 2})
cii.show({"a": 1, "b": 2}, show_comments=False)
```

`show_comments` has the same meaning as in `inspect`.

## `compare(obj1, obj2) -> None`

Print the diff between the internal structures of two objects of the same
type. Both objects must have the same Python type; otherwise `TypeError`
is raised.

```python
cii.compare({"a": 1}, {"a": 1, "b": 2})
```

The output starts with a `From:`/`To:` header showing the `repr` of both
objects, followed by sections like `Values changed:`,
`Iterable item added:`, `Dictionary item added:`, `Iterable item removed:`.
Fields starting with `_info_` are metadata, not real struct fields; use
`show_info=True` to include them in the diff (by default `_info_*`-only
changes are hidden, but `_info_repr` is always shown in the header).

If the objects are identical, nothing is printed (the diff is empty).

Raises `TypeError` if:
- the two objects have different Python types;
- either object type is not supported (see [Supported types](supported_types.md)).

> `compare` does not accept `show_comments`; it always diffs the full
> structure, including `_info_*` metadata when `show_info=True`.

## `get_structure(obj) -> dict`

Return the raw structure of the object as a dictionary. The shape depends on
the object type. For the meaning of `_info_*` fields, see
[Legend](legend.md).

Every object has the common fields:

```
# keys: _info_repr, _info_ptr, _info_type, _info_type_py
```

`_info_repr` is `repr(obj)`, `_info_ptr` is the address of `obj`,
`_info_type` is the C type name (`"PyDictObject *"`, etc.), and
`_info_type_py` is the Python type name (`"dict"`, `"set"`, etc.).

For `dict` (`DictStructure`):

```python
structure = cii.get_structure({"a": 1})
# keys: _info_repr, _info_ptr, _info_type, _info_type_py,
#       ma_used, _info_type_ma_used,
#       _info_ptr_ma_keys, _info_type_ma_keys,
#       _info_ptr_ma_values, _info_type_ma_values,
#       ma_keys, ma_values (optional)
#
# inside ma_keys:
#   dk_refcnt, _info_type_dk_refcnt,
#   dk_log2_size, _info_type_dk_log2_size,
#   dk_log2_index_bytes, _info_type_dk_log2_index_bytes,
#   dk_kind, _info_type_dk_kind, _info_dk_kind,
#   dk_version, _info_type_dk_version,
#   dk_usable, _info_type_dk_usable,
#   dk_nentries, _info_type_dk_nentries,
#   dk_indices, _info_dk_indices,
#   _info_ptr_dk_indices, _info_type_dk_indices,
#   _info_dk_indices_elem_size, _info_dk_indices_elem_type,
#   dk_entries, _info_values_dk_entries,
#   _info_dk_entries_elem_size, _info_dk_entries_elem_type
```

For `set` and `frozenset` (`SetStructure`):

```python
structure = cii.get_structure({1, 2})
# keys: _info_repr, _info_ptr, _info_type, _info_type_py,
#       fill, _info_type_fill, used, _info_type_used,
#       mask, _info_type_mask, hash, _info_type_hash,
#       finger, _info_type_finger,
#       _info_ptr_table, _info_type_table, table, _info_values_table,
#       _info_ptr_smalltable, _info_type_smalltable, _info_size_smalltable,
#       smalltable, _info_values_smalltable,
#       weakreflist
```

For `list` (`ListStructure`):

```python
structure = cii.get_structure([1, 2, 3])
# keys: _info_repr, _info_ptr, _info_type, _info_type_py,
#       ob_size, _info_type_ob_size,
#       allocated, _info_type_allocated,
#       _info_ptr_ob_item, _info_type_ob_item,
#       ob_item, _info_values_ob_item
```

For `tuple` (`TupleStructure`):

```python
structure = cii.get_structure((1, 2, 3))
# keys: _info_repr, _info_ptr, _info_type, _info_type_py,
#       ob_size, _info_type_ob_size,
#       _info_ptr_ob_item, _info_type_ob_item,
#       ob_item, _info_values_ob_item
#       + ob_hash, _info_type_ob_hash (3.14+)
```

For `int` (`IntStructure`):

```python
structure = cii.get_structure(42)
# keys: _info_repr, _info_ptr, _info_type, _info_type_py,
#       _info_ndigits, _info_sign,
#       _info_digit_size, _info_bits_per_digit,
#       _info_ptr_ob_digit, _info_type_ob_digit,
#       ob_digit, _info_layout
#       + ob_size, _info_type_ob_size (3.11)
#       + lv_tag, _info_type_lv_tag,
#         _info_lv_tag_sign_bits, _info_lv_tag_digit_count (3.12+)
```

Fields without the `_info_` prefix are real struct fields. Fields with the
prefix are metadata: `_info_type_<field>` is the C type name,
`_info_ptr_<field>` is the address of the field, `_info_values_<array>` is
a parallel list of real values for an array that stores addresses.
`_info_dk_indices` is a parallel list of string labels (`"EMPTY"`,
`"DUMMY"`, or `str(index)`) for `dk_indices`. `_info_dk_kind` is the
string name of `dk_kind` (`"GENERAL"`, `"UNICODE"`, `"SPLIT"`).

## `DictTracker`

Wraps a `dict` and prints a diff of its internal structure after each
mutation. For `__getitem__`, `__setitem__`, and `__delitem__`, it also
emulates the CPython probing algorithm
(`perturb >>= PERTURB_SHIFT; i = (5*i + 1 + perturb) & mask`) and prints
the probing steps as a `PrettyTable` before the diff.

```python
from cpython_internals_inspector.trackers.trk_dict import DictTracker

d = {"a": 1}
tracker = DictTracker(d)
tracker["b"] = 2
del tracker["a"]
tracker.pop("b")
```

Supported operations:

| Method | Description |
|--------|-------------|
| `tracker[key]` | Read a value; print probing steps. |
| `tracker[key] = value` | Set a value; print probing steps and the diff. |
| `del tracker[key]` | Delete a key; print probing steps and the diff. |
| `tracker.pop(key)` | Pop a key and print the diff. |
| `tracker.popitem()` | Pop the last item and print the diff. |
| `tracker.setdefault(key, default)` | Set default and print the diff. |
| `tracker.update(*args, **kwargs)` | Update and print the diff. |
| `tracker.clear()` | Clear the dict and print the diff. |
| `tracker.object` | Return the wrapped object. |
| `tracker.state` | Return the last captured structure. |
| `tracker.inspect()` | Return the `inspect()` report for the wrapped object. |
| `tracker.show()` | Print the `show()` report for the wrapped object. |

To run probing without a tracker, use `emulate_probing` from
`cpython_internals_inspector.trackers.probing`:

```python
from cpython_internals_inspector.trackers.probing import emulate_probing

structure = cii.get_structure({"a": 1, "b": 2})
print(emulate_probing("b", structure))
```

## `ListTracker`

Wraps a `list` and prints a diff of its internal structure after each
mutation.

```python
from cpython_internals_inspector.trackers.trk_list import ListTracker

lst = [1, 2]
tracker = ListTracker(lst)
tracker.append(3)
tracker[0] = 10
tracker.pop()
```

Supported operations:

| Method | Description |
|--------|-------------|
| `tracker[index]` | Read a value. |
| `tracker[index] = value` | Set a value (or slice) and print the diff. |
| `del tracker[index]` | Delete a value (or slice) and print the diff. |
| `tracker.append(obj)` | Append and print the diff. |
| `tracker.extend(iterable)` | Extend and print the diff. |
| `tracker.insert(index, obj)` | Insert and print the diff. |
| `tracker.remove(obj)` | Remove and print the diff. |
| `tracker.pop(index=-1)` | Pop and print the diff. |
| `tracker.sort(*, key=None, reverse=False)` | Sort and print the diff. |
| `tracker.reverse()` | Reverse and print the diff. |
| `tracker.clear()` | Clear the list and print the diff. |
| `tracker.object` | Return the wrapped object. |
| `tracker.state` | Return the last captured structure. |
| `tracker.inspect()` | Return the `inspect()` report for the wrapped object. |
| `tracker.show()` | Print the `show()` report for the wrapped object. |

## `SetTracker`

Wraps a `set` and prints a diff of its internal structure after each
mutation.

```python
from cpython_internals_inspector.trackers.trk_set import SetTracker

s = {1, 2}
tracker = SetTracker(s)
tracker.add(3)
tracker.remove(1)
tracker.pop()
```

Supported operations:

| Method | Description |
|--------|-------------|
| `tracker.add(obj)` | Add an element and print the diff. |
| `tracker.remove(obj)` | Remove an element and print the diff. |
| `tracker.discard(obj)` | Discard an element and print the diff. |
| `tracker.pop()` | Pop an arbitrary element and print the diff. |
| `tracker.update(*others)` | Update and print the diff. |
| `tracker.intersection_update(*others)` | Intersect in place and print the diff. |
| `tracker.difference_update(*others)` | Subtract in place and print the diff. |
| `tracker.symmetric_difference_update(other)` | Symmetric difference in place and print the diff. |
| `tracker.clear()` | Clear the set and print the diff. |
| `tracker.object` | Return the wrapped object. |
| `tracker.state` | Return the last captured structure. |
| `tracker.inspect()` | Return the `inspect()` report for the wrapped object. |
| `tracker.show()` | Print the `show()` report for the wrapped object. |

## Types

```python
Inspectable = (
    dict[Any, Any]
    | frozenset[Any]
    | list[Any]
    | set[Any]
    | tuple[Any, ...]
    | int
)
```

`inspect`, `show`, `compare`, and `get_structure` accept objects of this
type.

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also.tmpl -->
## See also

- [Index](index.md) — documentation index.
- [Legend](legend.md) — C types, column names, and `_info_*` metadata.
- [README](../../README.md) — project overview.
<!-- docsub: end -->
