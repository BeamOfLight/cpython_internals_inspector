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
ptr: 0x76849d90d9a0
repr: {'c', 'a', 't'}
sys.getsizeof: 216

+------------------------------------------------------+
|                 PySetObject *object                  |
+-------------+----------------+------+----------------+
| field       | type           | size | value          |
+-------------+----------------+------+----------------+
| ob_refcnt   | Py_ssize_t     | 8    | 5              |
| ob_type     | PyTypeObject * | 8    | 0xa8b480       |
| gc_head     | PyGC_Head      | 16   | PyGC_Head      |
| fill        | Py_ssize_t     | 8    | 3              |
| used        | Py_ssize_t     | 8    | 3              |
| mask        | Py_ssize_t     | 8    | 0x7            |
| hash        | Py_hash_t      | 8    | -0x1           |
| finger      | Py_ssize_t     | 8    | 0              |
| table       | setentry *     | 8    | 0x76849d90d9e0 |
| smalltable  | setentry[]     | 128  | 0x76849d90d9e0 |
| weakreflist | PyObject *     | 8    | NULL           |
+-------------+----------------+------+----------------+
| table_table |                | 0    |                |
+-------------+----------------+------+----------------+
| total_size  |                | 216  |                |
+-------------+----------------+------+----------------+

+--------------------------------+
|            setentry            |
+------------+------------+------+
| field      | type       | size |
+------------+------------+------+
| hash       | Py_hash_t  | 8    |
| key        | PyObject * | 8    |
+------------+------------+------+
| total_size |            | 16   |
+------------+------------+------+

     +--------------------------------+
     |      setentry *smalltable      |
+---++---------------------+----------++------+
| n || hash                | key      || *key |
+---++---------------------+----------++------+
| 0 || -0x7357b74364664a08 | 0xae8350 ||  c   |
| 1 || 0x0                 | NULL     ||      |
| 2 || -0x47a24214284568be | 0xae82f0 ||  a   |
| 3 || 0x0                 | NULL     ||      |
| 4 || 0x0                 | NULL     ||      |
| 5 || 0x0                 | NULL     ||      |
| 6 || -0x24de9f7bf01300ba | 0xae8680 ||  t   |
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
ptr: 0x7b2f55c119a0
repr: frozenset({'t', 'a', 'c'})
sys.getsizeof: 216

+------------------------------------------------------+
|                 PySetObject *object                  |
+-------------+----------------+------+----------------+
| field       | type           | size | value          |
+-------------+----------------+------+----------------+
| ob_refcnt   | Py_ssize_t     | 8    | 5              |
| ob_type     | PyTypeObject * | 8    | 0xa8b940       |
| gc_head     | PyGC_Head      | 16   | PyGC_Head      |
| fill        | Py_ssize_t     | 8    | 3              |
| used        | Py_ssize_t     | 8    | 3              |
| mask        | Py_ssize_t     | 8    | 0x7            |
| hash        | Py_hash_t      | 8    | -0x1           |
| finger      | Py_ssize_t     | 8    | 0              |
| table       | setentry *     | 8    | 0x7b2f55c119e0 |
| smalltable  | setentry[]     | 128  | 0x7b2f55c119e0 |
| weakreflist | PyObject *     | 8    | NULL           |
+-------------+----------------+------+----------------+
| table_table |                | 0    |                |
+-------------+----------------+------+----------------+
| total_size  |                | 216  |                |
+-------------+----------------+------+----------------+

+--------------------------------+
|            setentry            |
+------------+------------+------+
| field      | type       | size |
+------------+------------+------+
| hash       | Py_hash_t  | 8    |
| key        | PyObject * | 8    |
+------------+------------+------+
| total_size |            | 16   |
+------------+------------+------+

     +-------------------------------+
     |      setentry *smalltable     |
+---++--------------------+----------++------+
| n || hash               | key      || *key |
+---++--------------------+----------++------+
| 0 || 0x0                | NULL     ||      |
| 1 || 0x0                | NULL     ||      |
| 2 || 0x0                | NULL     ||      |
| 3 || 0x0                | NULL     ||      |
| 4 || 0x2f00e08c2af46d0f | 0xae8680 ||  t   |
| 5 || 0x6999a4281ec9ab9d | 0xae82f0 ||  a   |
| 6 || 0x0                | NULL     ||      |
| 7 || 0x74442092214c7087 | 0xae8350 ||  c   |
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
