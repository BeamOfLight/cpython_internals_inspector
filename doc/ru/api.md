[English](../en/api.md) | [Русский](api.md)

# API

## Обзор

Пакет предоставляет три публичные функции и два класса-трекера:

| Имя | Тип | Описание |
|-----|-----|----------|
| `inspect(obj)` | функция | Возвращает человекочитаемый отчёт строкой. |
| `show(obj)` | функция | Печатает отчёт в stdout. |
| `get_structure(obj)` | функция | Возвращает «сырую» структуру в виде словаря. |
| `DictTracker` | класс | Отслеживает изменения в `dict`. |
| `SetTracker` | класс | Отслеживает изменения в `set`. |

> **`inspect` vs `show`:** `inspect(obj)` **возвращает** строку и ничего не
> печатает. `show(obj)` **печатает** отчёт в stdout и возвращает `None`.
> Используйте `inspect`, когда нужен текст программно, и `show` для
> быстрого интерактивного просмотра.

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

## `get_structure(obj) -> dict`

Вернуть «сырую» структуру объекта в виде словаря. Формат зависит от типа.

Для `dict` (`DictStructure`):

```python
structure = cii.get_structure({"a": 1})
# ключи: type, ma_used, ma_used_type, ma_keys_ptr, ma_keys_type,
#        ma_values_ptr, ma_values_type, ma_keys, ma_values (опционально)
```

Для `set` и `frozenset` (`SetStructure`):

```python
structure = cii.get_structure({1, 2})
# ключи: type, fill, fill_type, used, used_type, mask, mask_type,
#        hash, hash_type, finger, finger_type,
#        table_ptr, table_type, table,
#        smalltable_ptr, smalltable_size, smalltable_type, smalltable
```

У каждого скалярного поля есть парное `<field>_type` (имя C-типа), а для
указателей — `<field>_ptr` (адрес как целое число или `None`).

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
| `tracker.clear()` | Очистить словарь и напечатать diff. |
| `tracker.get_object()` | Вернуть обёрнутый объект. |
| `tracker.get_state()` | Вернуть последнюю снятую структуру. |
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
| `tracker.pop()` | Извлечь произвольный элемент и напечатать diff. |
| `tracker.clear()` | Очистить множество и напечатать diff. |
| `tracker.get_object()` | Вернуть обёрнутый объект. |
| `tracker.get_state()` | Вернуть последнюю снятую структуру. |
| `tracker.inspect()` | Вернуть отчёт `inspect()` для обёрнутого объекта. |
| `tracker.show()` | Напечатать отчёт `show()` для обёрнутого объекта. |

## Типы

```python
Inspectable = frozenset[Any] | dict[Any, Any] | set[Any]
```

`inspect`, `show` и `get_structure` принимают любой объект этого типа.

## См. также

[README](../../README.ru.md) — обзор проекта.
[Репозиторий на GitHub.](https://github.com/BeamOfLight/cpython_internals_inspector)
