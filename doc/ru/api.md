# API

[English](../en/api.md) | [Русский](api.md)

## Обзор

Пакет предоставляет четыре публичные функции и три класса-трекера:

| Имя | Тип | Описание |
|-----|-----|----------|
| `inspect(obj, *, show_comments=False)` | функция | Возвращает человекочитаемый отчёт строкой. |
| `show(obj, *, show_comments=False)` | функция | Печатает отчёт в stdout. |
| `compare(obj1, obj2)` | функция | Печатает diff двух объектов одного типа. |
| `get_structure(obj)` | функция | Возвращает «сырую» структуру в виде словаря. |
| `DictTracker` | класс | Отслеживает изменения в `dict`; эмулирует probing для `__getitem__`, `__setitem__`, `__delitem__`. |
| `ListTracker` | класс | Отслеживает изменения в `list`. |
| `SetTracker` | класс | Отслеживает изменения в `set`. |

> **`inspect` vs `show` vs `compare`:** `inspect(obj)` **возвращает**
> строку и ничего не печатает. `show(obj)` **печатает** отчёт в stdout и
> возвращает `None`. `compare(obj1, obj2)` **печатает** diff двух
> объектов одного типа и возвращает `None`. Используйте `inspect`, когда
> нужен текст программно, `show` для быстрого интерактивного просмотра, и
> `compare`, чтобы увидеть, что изменилось между двумя состояниями.
>
> `inspect` и `show` принимают keyword-only аргумент `show_comments`
> (по умолчанию `True`). Передайте `show_comments=False`, чтобы убрать
> колонку `comment` из таблиц, где она есть. `compare` и `get_structure`
> **не** принимают `show_comments`.

## `inspect(obj, *, show_comments=False) -> str`

Вернуть человекочитаемый отчёт для поддерживаемого объекта.

```python
import cpython_internals_inspector as cii

cii.inspect({"a": 1, "b": 2})
cii.inspect({"a": 1, "b": 2}, show_comments=False)  # без колонки `comment`
```

Аргументы:
- `obj` — объект для инспекции.
- `show_comments` — keyword-only. При `True` (по умолчанию) таблицы с
  колонкой `comment` её содержат; при `False` колонка опускается.
  Таблицы без комментариев (`ob_item`, `dk_indices`, `dk_entries`,
  `values`, `smalltable`/`table`) не затрагиваются.

Бросает `TypeError`, если тип объекта не поддерживается.

## `show(obj, *, show_comments=False) -> None`

Напечатать отчёт в stdout. Эквивалентно
`print(inspect(obj, show_comments=show_comments))`.

```python
cii.show({"a": 1, "b": 2})
cii.show({"a": 1, "b": 2}, show_comments=False)
```

`show_comments` имеет то же значение, что и в `inspect`.

## `compare(obj1, obj2) -> None`

Напечатать diff внутренних структур двух объектов одного типа. Оба
объекта должны иметь одинаковый Python-тип; иначе бросается `TypeError`.

```python
cii.compare({"a": 1}, {"a": 1, "b": 2})
```

Вывод начинается с шапки `From:`/`To:`, показывающей `repr` обоих
объектов, затем идут секции `Values changed:`, `Iterable item added:`,
`Dictionary item added:`, `Iterable item removed:`. Поля, начинающиеся
с `_info_`, — это метаданные, а не реальные поля структуры; используйте
`show_info=True`, чтобы включить их в diff (по умолчанию изменения
только в `_info_*` скрыты, но `_info_repr` всегда показывается в шапке).

Если объекты идентичны, ничего не печатается (diff пуст).

Бросает `TypeError`, если:
- у объектов разные Python-типы;
- тип хотя бы одного объекта не поддерживается (см.
  [Поддерживаемые типы](supported_types.md)).

> `compare` не принимает `show_comments`; он всегда сравнивает полную
> структуру, включая метаданные `_info_*` при `show_info=True`.

## `get_structure(obj) -> dict`

Вернуть «сырую» структуру объекта в виде словаря. Формат зависит от типа.
Значение полей `_info_*` описано в [Условных обозначениях](legend.md).

У каждого объекта есть общие поля:

```
# ключи: _info_repr, _info_ptr, _info_type, _info_type_py
```

`_info_repr` — это `repr(obj)`, `_info_ptr` — адрес `obj`, `_info_type` —
имя C-типа (`"PyDictObject *"` и т.д.), `_info_type_py` — имя
Python-типа (`"dict"`, `"set"` и т.д.).

Для `dict` (`DictStructure`):

```python
structure = cii.get_structure({"a": 1})
# ключи: _info_repr, _info_ptr, _info_type, _info_type_py,
#        ma_used, _info_type_ma_used,
#        _info_ptr_ma_keys, _info_type_ma_keys,
#        _info_ptr_ma_values, _info_type_ma_values,
#        ma_keys, ma_values (опционально)
#
# внутри ma_keys:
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

Для `set` и `frozenset` (`SetStructure`):

```python
structure = cii.get_structure({1, 2})
# ключи: _info_repr, _info_ptr, _info_type, _info_type_py,
#        fill, _info_type_fill, used, _info_type_used,
#        mask, _info_type_mask, hash, _info_type_hash,
#        finger, _info_type_finger,
#        _info_ptr_table, _info_type_table, table, _info_values_table,
#        _info_ptr_smalltable, _info_type_smalltable, _info_size_smalltable,
#        smalltable, _info_values_smalltable,
#        weakreflist
```

Для `list` (`ListStructure`):

```python
structure = cii.get_structure([1, 2, 3])
# ключи: _info_repr, _info_ptr, _info_type, _info_type_py,
#        ob_size, _info_type_ob_size,
#        allocated, _info_type_allocated,
#        _info_ptr_ob_item, _info_type_ob_item,
#        ob_item, _info_values_ob_item
```

Для `tuple` (`TupleStructure`):

```python
structure = cii.get_structure((1, 2, 3))
# ключи: _info_repr, _info_ptr, _info_type, _info_type_py,
#        ob_size, _info_type_ob_size,
#        _info_ptr_ob_item, _info_type_ob_item,
#        ob_item, _info_values_ob_item
#        + ob_hash, _info_type_ob_hash (3.14+)
```

Для `int` (`IntStructure`):

```python
structure = cii.get_structure(42)
# ключи: _info_repr, _info_ptr, _info_type, _info_type_py,
#        _info_ndigits, _info_sign,
#        _info_digit_size, _info_bits_per_digit,
#        _info_ptr_ob_digit, _info_type_ob_digit,
#        ob_digit, _info_layout
#        + ob_size, _info_type_ob_size (3.11)
#        + lv_tag, _info_type_lv_tag,
#          _info_lv_tag_sign_bits, _info_lv_tag_digit_count (3.12+)
```

Поля без префикса `_info_` — это реальные поля структуры. Поля с
префиксом — метаданные: `_info_type_<field>` — имя C-типа,
`_info_ptr_<field>` — адрес поля, `_info_values_<array>` — параллельный
список реальных значений для массива, который хранит адреса.
`_info_dk_indices` — параллельный список строковых меток (`"EMPTY"`,
`"DUMMY"` или `str(index)`) для `dk_indices`. `_info_dk_kind` —
строковое имя `dk_kind` (`"GENERAL"`, `"UNICODE"`, `"SPLIT"`).

## `DictTracker`

Оборачивает `dict` и печатает diff внутренней структуры после каждой
мутации. Для `__getitem__`, `__setitem__` и `__delitem__` он также
эмулирует алгоритм пробирования CPython
(`perturb >>= PERTURB_SHIFT; i = (5*i + 1 + perturb) & mask`) и печатает
шаги пробирования в виде `PrettyTable` перед diff.

```python
from cpython_internals_inspector.trackers.trk_dict import DictTracker

d = {"a": 1}
tracker = DictTracker(d)
tracker["b"] = 2
del tracker["a"]
tracker.pop("b")
```

Поддерживаемые операции:

| Метод | Описание |
|-------|----------|
| `tracker[key]` | Прочитать значение; напечатать шаги пробирования. |
| `tracker[key] = value` | Записать значение; напечатать шаги пробирования и diff. |
| `del tracker[key]` | Удалить ключ; напечатать шаги пробирования и diff. |
| `tracker.pop(key)` | Извлечь ключ и напечатать diff. |
| `tracker.popitem()` | Извлечь последний элемент и напечатать diff. |
| `tracker.setdefault(key, default)` | Установить default и напечатать diff. |
| `tracker.update(*args, **kwargs)` | Обновить и напечатать diff. |
| `tracker.clear()` | Очистить словарь и напечатать diff. |
| `tracker.object` | Вернуть обёрнутый объект. |
| `tracker.state` | Вернуть последнюю снятую структуру. |
| `tracker.inspect()` | Вернуть отчёт `inspect()` для обёрнутого объекта. |
| `tracker.show()` | Напечатать отчёт `show()` для обёрнутого объекта. |

Чтобы запустить пробирование без трекера, используйте `emulate_probing`
из `cpython_internals_inspector.trackers.probing`:

```python
from cpython_internals_inspector.trackers.probing import emulate_probing

structure = cii.get_structure({"a": 1, "b": 2})
print(emulate_probing("b", structure))
```

## `ListTracker`

Оборачивает `list` и печатает diff внутренней структуры после каждой
мутации.

```python
from cpython_internals_inspector.trackers.trk_list import ListTracker

lst = [1, 2]
tracker = ListTracker(lst)
tracker.append(3)
tracker[0] = 10
tracker.pop()
```

Поддерживаемые операции:

| Метод | Описание |
|-------|----------|
| `tracker[index]` | Прочитать значение. |
| `tracker[index] = value` | Записать значение (или срез) и напечатать diff. |
| `del tracker[index]` | Удалить значение (или срез) и напечатать diff. |
| `tracker.append(obj)` | Добавить в конец и напечатать diff. |
| `tracker.extend(iterable)` | Расширить и напечатать diff. |
| `tracker.insert(index, obj)` | Вставить и напечатать diff. |
| `tracker.remove(obj)` | Удалить и напечатать diff. |
| `tracker.pop(index=-1)` | Извлечь и напечатать diff. |
| `tracker.sort(*, key=None, reverse=False)` | Отсортировать и напечатать diff. |
| `tracker.reverse()` | Развернуть и напечатать diff. |
| `tracker.clear()` | Очистить список и напечатать diff. |
| `tracker.object` | Вернуть обёрнутый объект. |
| `tracker.state` | Вернуть последнюю снятую структуру. |
| `tracker.inspect()` | Вернуть отчёт `inspect()` для обёрнутого объекта. |
| `tracker.show()` | Напечатать отчёт `show()` для обёрнутого объекта. |

## `SetTracker`

Оборачивает `set` и печатает diff внутренней структуры после каждой
мутации.

```python
from cpython_internals_inspector.trackers.trk_set import SetTracker

s = {1, 2}
tracker = SetTracker(s)
tracker.add(3)
tracker.remove(1)
tracker.pop()
```

Поддерживаемые операции:

| Метод | Описание |
|-------|----------|
| `tracker.add(obj)` | Добавить элемент и напечатать diff. |
| `tracker.remove(obj)` | Удалить элемент и напечатать diff. |
| `tracker.discard(obj)` | Удалить элемент (без ошибки) и напечатать diff. |
| `tracker.pop()` | Извлечь произвольный элемент и напечатать diff. |
| `tracker.update(*others)` | Обновить и напечатать diff. |
| `tracker.intersection_update(*others)` | Пересечь на месте и напечатать diff. |
| `tracker.difference_update(*others)` | Вычесть на месте и напечатать diff. |
| `tracker.symmetric_difference_update(other)` | Симметричная разность на месте и напечатать diff. |
| `tracker.clear()` | Очистить множество и напечатать diff. |
| `tracker.object` | Вернуть обёрнутый объект. |
| `tracker.state` | Вернуть последнюю снятую структуру. |
| `tracker.inspect()` | Вернуть отчёт `inspect()` для обёрнутого объекта. |
| `tracker.show()` | Напечатать отчёт `show()` для обёрнутого объекта. |

## Типы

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

`inspect`, `show`, `compare` и `get_structure` принимают объекты этого
типа.

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also.tmpl -->
## См. также

- [Индекс](index.md) — оглавление документации.
- [Условные обозначения](legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
