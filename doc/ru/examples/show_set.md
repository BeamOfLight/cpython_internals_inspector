[English](../../en/examples/show_set.md) | [Русский](show_set.md)

# Примеры множества

`set` и `frozenset` используют одинаковый layout `PySetObject`.
Разница — в поле `hash`: для `set` оно всегда `-1` (не используется),
для `frozenset` — кэшированный хэш (или `-1`, если ещё не вычислен).

О значении полей `_info_*` и разделителе `||` в таблицах массивов см.
[Условные обозначения](../legend.md).

## Set

`cii.show(set("cat"))` — обратите внимание:

- `fill = 3`: три заполненных слота (активные + dummy). Удалений ещё
  не было, поэтому `fill == used`.
- `used = 3`: три активных элемента (`len(set("cat")) == 3`).
- `mask = 0x7`: таблица имеет `mask + 1 = 8` слотов.
- `hash = -0x1`: обычный `set` не использует поле кэшированного хэша.
- `smalltable` имеет `PySet_MINSIZE = 8` строк; три из них содержат
  ключ (`c`, `a`, `t`), остальные — `NULL`.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_set/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show(set("cat"))
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_set/0_out_py314.tmpl -->
```
type: set
ptr: 0x76e79e30d9a0
repr: {'c', 'a', 't'}

+-------------------------------------------------------------------------------------+
|                                 PySetObject *object                                 |
+------------+------------+----------------+------------------------------------------+
| type       | field      | value          | comment                                  |
+------------+------------+----------------+------------------------------------------+
| Py_ssize_t | fill       | 3              | Number of filled slots (active + dummy). |
|            |            |                | Resize is triggered when fill > mask/2.  |
| Py_ssize_t | used       | 3              | Number of active entries (len of the     |
|            |            |                | set).                                    |
| Py_ssize_t | mask       | 0x7            | Mask for table index: idx = hash & mask. |
| Py_hash_t  | hash       | -0x1           | Cached hash of the frozenset (-1 if not  |
|            |            |                | yet computed). For a regular set this    |
|            |            |                | field is not used.                       |
| Py_ssize_t | finger     | 0              | Search finger: starting index for the    |
|            |            |                | next lookup.                             |
| setentry * | table      | 0x76e79e30d9e0 | Hash table with mask+1 entries. Entries  |
|            |            |                | are setentry {key, hash}. key == NULL    |
|            |            |                | means empty slot, key == _PySet_Dummy    |
|            |            |                | means deleted slot.                      |
| setentry[] | smalltable | 0x76e79e30d9e0 | The table points to a fixed-size         |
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
| 0 || -0x5834b121d7319ae8 | 0xae8350 ||  c   |
| 1 || 0x3b6595b13a4fa669  | 0xae82f0 ||  a   |
| 2 || 0x0                 | NULL     ||      |
| 3 || 0x0                 | NULL     ||      |
| 4 || 0x0                 | NULL     ||      |
| 5 || 0x1aeebb5b3ec67665  | 0xae8680 ||  t   |
| 6 || 0x0                 | NULL     ||      |
| 7 || 0x0                 | NULL     ||      |
+---++---------------------+----------++------+

```
<!-- docsub: end #code -->

Строки `smalltable` показывают `hash` и `key` (адрес) плюс `*key`
(разыменованное значение). Строки с `key = NULL` — пустые слоты.
Порядок `c`, `a`, `t` в таблице — это порядок их хэш-слотов, а не
порядок вставки: `set` не сохраняет порядок вставки.

## Frozenset

`cii.show(frozenset("cat"))` — обратите внимание:

- `hash = -0x1`, если хэш ещё не вычислен. Если вызвать
  `hash(frozenset("cat"))` до `cii.show`, поле будет содержать
  кэшированный хэш.
- Всё остальное такое же, как у `set`: `fill`, `used`, `mask` и layout
  `smalltable` не зависят от изменяемости.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_frozenset/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show(frozenset("cat"))
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_frozenset/0_out_py314.tmpl -->
```
type: frozenset
ptr: 0x732f45e119a0
repr: frozenset({'c', 'a', 't'})

+-------------------------------------------------------------------------------------+
|                                 PySetObject *object                                 |
+------------+------------+----------------+------------------------------------------+
| type       | field      | value          | comment                                  |
+------------+------------+----------------+------------------------------------------+
| Py_ssize_t | fill       | 3              | Number of filled slots (active + dummy). |
|            |            |                | Resize is triggered when fill > mask/2.  |
| Py_ssize_t | used       | 3              | Number of active entries (len of the     |
|            |            |                | set).                                    |
| Py_ssize_t | mask       | 0x7            | Mask for table index: idx = hash & mask. |
| Py_hash_t  | hash       | -0x1           | Cached hash of the frozenset (-1 if not  |
|            |            |                | yet computed). For a regular set this    |
|            |            |                | field is not used.                       |
| Py_ssize_t | finger     | 0              | Search finger: starting index for the    |
|            |            |                | next lookup.                             |
| setentry * | table      | 0x732f45e119e0 | Hash table with mask+1 entries. Entries  |
|            |            |                | are setentry {key, hash}. key == NULL    |
|            |            |                | means empty slot, key == _PySet_Dummy    |
|            |            |                | means deleted slot.                      |
| setentry[] | smalltable | 0x732f45e119e0 | The table points to a fixed-size         |
|            |            |                | smalltable for small tables or to        |
|            |            |                | additional malloc'ed memory for bigger   |
|            |            |                | tables. The table pointer is never NULL  |
|            |            |                | which saves us from repeated runtime     |
|            |            |                | null-tests.                              |
+------------+------------+----------------+------------------------------------------+

     +-------------------------------+
     |      setentry *smalltable     |
+---++--------------------+----------++------+
| n || hash               | key      || *key |
+---++--------------------+----------++------+
| 0 || 0x7334a8310cdc8538 | 0xae8350 ||  c   |
| 1 || 0x1456bc6e1ffe6af1 | 0xae82f0 ||  a   |
| 2 || 0x0                | NULL     ||      |
| 3 || 0x0                | NULL     ||      |
| 4 || 0x1dc424a8b32590a4 | 0xae8680 ||  t   |
| 5 || 0x0                | NULL     ||      |
| 6 || 0x0                | NULL     ||      |
| 7 || 0x0                | NULL     ||      |
+---++--------------------+----------++------+

```
<!-- docsub: end #code -->

`frozenset` неизменяем, поэтому `fill` и `used` никогда не меняются
после создания. Поле `hash` может быть `-1` (не вычислен) или числом
(кэшировано после вызова `hash()`). Для обычного `set` `hash` всегда
`-1`.

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md) — оглавление документации.
- [Условные обозначения](../legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
