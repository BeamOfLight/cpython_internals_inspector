[English](api.md) | [Русский](../ru/api.md)

# API

## Overview

The package exposes three public functions and three tracker classes:

| Name | Kind | Description |
|------|------|-------------|
| `inspect(obj)` | function | Returns a human-readable report as a string. |
| `show(obj)` | function | Prints the report to stdout. |
| `get_structure(obj)` | function | Returns the raw structure as a dict. |
| `DictTracker` | class | Tracks changes to a `dict`. |
| `ListTracker` | class | Tracks changes to a `list`. |
| `SetTracker` | class | Tracks changes to a `set`. |

> **`inspect` vs `show`:** `inspect(obj)` **returns** a string and does not
> print anything. `show(obj)` **prints** the report to stdout and returns
> `None`. Use `inspect` when you need the text programmatically, and `show`
> for quick interactive inspection.

## `inspect(obj) -> str`

Return a human-readable report for a supported object.

```python
import cpython_internals_inspector as cii

cii.inspect({"a": 1, "b": 2})
```

Raises `TypeError` if the object type is not supported.

## `show(obj) -> None`

Print the report to stdout. Equivalent to `print(inspect(obj))`.

```python
cii.show({"a": 1, "b": 2})
```

## `get_structure(obj) -> dict`

Return the raw structure of the object as a dictionary. The shape depends on
the object type.

For `dict` (`DictStructure`):

```python
structure = cii.get_structure({"a": 1})
# keys: type, type_py, repr, ptr,
#       ma_used, ma_used_type,
#       ma_keys_ptr, ma_keys_type,
#       ma_values_ptr, ma_values_type,
#       ma_keys, ma_values (optional)
```

For `set` and `frozenset` (`SetStructure`):

```python
structure = cii.get_structure({1, 2})
# keys: type, type_py, repr, ptr,
#       fill, fill_type, used, used_type, mask, mask_type,
#       hash, hash_type, finger, finger_type,
#       table_ptr, table_type, table,
#       smalltable_ptr, smalltable_size, smalltable_type, smalltable
```

For `list` (`ListStructure`):

```python
structure = cii.get_structure([1, 2, 3])
# keys: type, type_py, repr, ptr,
#       ob_size, ob_size_type,
#       allocated, allocated_type,
#       ob_item_ptr, ob_item_type, ob_item
```

For `tuple` (`TupleStructure`):

```python
structure = cii.get_structure((1, 2, 3))
# keys: type, type_py, repr, ptr,
#       ob_size, ob_size_type,
#       ob_item_ptr, ob_item_type, ob_item
```

For `int` (`IntStructure`):

```python
structure = cii.get_structure(42)
# keys: type, type_py, repr, ptr,
#       ndigits, ndigits_type, sign, sign_type,
#       digit_size, digit_size_type,
#       bits_per_digit, bits_per_digit_type,
#       ob_digit_ptr, ob_digit_type, ob_digit, layout
#       + ob_size (3.11) or lv_tag, lv_tag_sign_bits, lv_tag_digit_count (3.12+)
```

Every scalar field has a companion `<field>_type` (the C type name). Pointer
fields have a companion `<field>_ptr` (the address as an integer or `None`).
The common `type` field is the C type name (`"PyDictObject *"`, etc.),
`type_py` is the Python type name (`"dict"`, `"set"`, etc.).

## `DictTracker`

Wraps a `dict` and prints a diff of its internal structure after each
mutation.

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
| `tracker[key]` | Read a value. |
| `tracker[key] = value` | Set a value and print the diff. |
| `del tracker[key]` | Delete a key and print the diff. |
| `tracker.pop(key)` | Pop a key and print the diff. |
| `tracker.popitem()` | Pop the last item and print the diff. |
| `tracker.setdefault(key, default)` | Set default and print the diff. |
| `tracker.update(*args, **kwargs)` | Update and print the diff. |
| `tracker.clear()` | Clear the dict and print the diff. |
| `tracker.get_object()` | Return the wrapped object. |
| `tracker.get_state()` | Return the last captured structure. |
| `tracker.inspect()` | Return the `inspect()` report for the wrapped object. |
| `tracker.show()` | Print the `show()` report for the wrapped object. |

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
| `tracker.get_object()` | Return the wrapped object. |
| `tracker.get_state()` | Return the last captured structure. |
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
| `tracker.get_object()` | Return the wrapped object. |
| `tracker.get_state()` | Return the last captured structure. |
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

`inspect`, `show`, and `get_structure` accept any object of this type.

<!-- docsub: begin -->
<!-- docsub: include templates/static/en/see_also.tmpl -->
## See also

- [README](../../README.md) — project overview.
- [GitHub repository.](https://github.com/BeamOfLight/cpython_internals_inspector)
<!-- docsub: end -->
