# API

[English](../en/api.md) | [Русский](api.md)

## Обзор

Пакет предоставляет четыре публичные функции и три класса-трекера:

| Имя | Тип | Описание |
|-----|-----|----------|
| `inspect(obj)` | функция | Возвращает человекочитаемый отчёт строкой. |
| `show(obj)` | функция | Печатает отчёт в stdout. |
| `compare(obj1, obj2)` | функция | Печатает diff двух объектов одного типа. |
| `get_structure(obj)` | функция | Возвращает «сырую» структуру в виде словаря. |
| `DictTracker` | класс | Отслеживает изменения в `dict`. |
| `ListTracker` | класс | Отслеживает изменения в `list`. |
| `SetTracker` | класс | Отслеживает изменения в `set`. |

> **`inspect` vs `show` vs `compare`:** `inspect(obj)` **возвращает**
> строку и ничего не печатает. `show(obj)` **печатает** отчёт в stdout и
> возвращает `None`. `compare(obj1, obj2)` **печатает** diff двух
> объектов одного типа и возвращает `None`. Используйте `inspect`, когда
> нужен текст программно, `show` для быстрого интерактивного просмотра, и
> `compare`, чтобы увидеть, что изменилось между двумя состояниями.

## `inspect(obj) -> str`

Вернуть человекочитаемый отчёт для поддерживаемого объекта.

```python
import cpython_internals_inspector as cii

cii.inspect({"a": 1, "b": 2})
```

Бросает `TypeError`, если тип объекта не поддерживается.

## `show(obj) -> None`

Напечатать отчёт в stdout. Эквивалентно `print(inspect(obj))`.

```python
cii.show({"a": 1, "b": 2})
```

## `compare(obj1, obj2) -> None`

Напечатать diff внутренних структур двух объектов одного типа. Оба
объекта должны иметь одинаковый Python-тип; иначе бросается `TypeError`.

```python
cii.compare({"a": 1}, {"a": 1, "b": 2})
```

Вывод использует то же форматирование, что и diff трекеров
(`DictTracker`, `ListTracker`, `SetTracker`): секции `Values changed:`,
`Iterable item added:`, `Dictionary item added:`, `Iterable item removed:`.
Если объекты идентичны, ничего не печатается (diff пуст).

Бросает `TypeError`, если:
- у объектов разные Python-типы;
- тип хотя бы одного объекта не поддерживается (см.
  [Поддерживаемые типы](supported_types.md)).

## `get_structure(obj) -> dict`

Вернуть «сырую» структуру объекта в виде словаря. Формат зависит от типа.

Для `dict` (`DictStructure`):

```python
structure = cii.get_structure({"a": 1})
# ключи: type, type_py, repr, ptr,
#        ma_used, ma_used_type,
#        ma_keys_ptr, ma_keys_type,
#        ma_values_ptr, ma_values_type,
#        ma_keys, ma_values (опционально)
```

Для `set` и `frozenset` (`SetStructure`):

```python
structure = cii.get_structure({1, 2})
# ключи: type, type_py, repr, ptr,
#        fill, fill_type, used, used_type, mask, mask_type,
#        hash, hash_type, finger, finger_type,
#        table_ptr, table_type, table,
#        smalltable_ptr, smalltable_size, smalltable_type, smalltable
```

Для `list` (`ListStructure`):

```python
structure = cii.get_structure([1, 2, 3])
# ключи: type, type_py, repr, ptr,
#        ob_size, ob_size_type,
#        allocated, allocated_type,
#        ob_item_ptr, ob_item_type, ob_item
```

Для `tuple` (`TupleStructure`):

```python
structure = cii.get_structure((1, 2, 3))
# ключи: type, type_py, repr, ptr,
#        ob_size, ob_size_type,
#        ob_item_ptr, ob_item_type, ob_item
```

Для `int` (`IntStructure`):

```python
structure = cii.get_structure(42)
# ключи: type, type_py, repr, ptr,
#        ndigits, ndigits_type, sign, sign_type,
#        digit_size, digit_size_type,
#        bits_per_digit, bits_per_digit_type,
#        ob_digit_ptr, ob_digit_type, ob_digit, layout
#        + ob_size (3.11) или lv_tag, lv_tag_sign_bits, lv_tag_digit_count (3.12+)
```

У каждого скалярного поля есть парное `<field>_type` (имя C-типа). У
полей-указателей есть парное `<field>_ptr` (адрес как целое число или
`None`). Общее поле `type` — это имя C-типа (`"PyDictObject *"` и т.д.),
`type_py` — имя Python-типа (`"dict"`, `"set"` и т.д.).

## `DictTracker`

Оборачивает `dict` и печатает diff внутренней структуры после каждой
мутации.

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
| `tracker[key]` | Прочитать значение. |
| `tracker[key] = value` | Записать значение и напечатать diff. |
| `del tracker[key]` | Удалить ключ и напечатать diff. |
| `tracker.pop(key)` | Извлечь ключ и напечатать diff. |
| `tracker.popitem()` | Извлечь последний элемент и напечатать diff. |
| `tracker.setdefault(key, default)` | Установить default и напечатать diff. |
| `tracker.update(*args, **kwargs)` | Обновить и напечатать diff. |
| `tracker.clear()` | Очистить словарь и напечатать diff. |
| `tracker.object` | Вернуть обёрнутый объект. |
| `tracker.state` | Вернуть последнюю снятую структуру. |
| `tracker.inspect()` | Вернуть отчёт `inspect()` для обёрнутого объекта. |
| `tracker.show()` | Напечатать отчёт `show()` для обёрнутого объекта. |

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
- [README](../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
