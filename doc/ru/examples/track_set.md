[English](../../en/examples/track_set.md) | [Русский](track_set.md)

# Примеры SetTracker

`SetTracker` оборачивает `set` и печатает diff внутренней структуры
после каждой мутации. Diff использует тот же формат, что и `compare()`:
шапка `From:`/`To:` с `repr`, затем секции `Values changed:` и
`Iterable item removed:`.

О значении полей `_info_*` и разделителе `||` в таблицах массивов см.
[Условные обозначения](../legend.md).

## 1. Add

`SetTracker(set("abc"))`, затем `add("d")`. Обратите внимание:

- `fill: 3 => 4`, `used: 3 => 4` — один новый активный слот.
- `table[N].hash` и `smalltable[N].hash` — слот, который был пустым
  (`hash = 0x0`, `key = NULL`), теперь содержит хэш и адрес ключа.
- `_info_values_table[N]` и `_info_values_smalltable[N]` —
  разыменованное значение изменилось с `NULL` на `d`.

`table` и `smalltable` указывают на одну память для маленького set,
поэтому diff показывает изменения в обоих: инспектор печатает оба
массива, хотя они алиасят.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

s = cii.SetTracker(set("abc"))
s.add("d")
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/0_out_py314.tmpl -->
```
From: {'a', 'c', 'b'}
To:   {'d', 'a', 'c', 'b'}

Values changed:
  _info_values__smalltable[1]                             NULL => d
  _info_values__table[1]                                  NULL => d
  fill                                                       3 => 4
  ob_refcnt                                                  4 => 2
  smalltable[1].hash                                       0x0 => 0x7e4d91970ccf55e1
  smalltable[1].key                                       NULL => 11436928
  table[1].hash                                            0x0 => 0x7e4d91970ccf55e1
  table[1].key                                            NULL => 11436928
  used                                                       3 => 4

```
<!-- docsub: end #code -->

## 2. Show

`tracker.show()` печатает полный отчёт `inspect()`. Обратите внимание:

- `fill = 4`, `used = 4`: четыре заполненных слота, удалений не было.
- `smalltable` имеет `PySet_MINSIZE = 8` строк; четыре содержат ключ,
  четыре — `NULL`.
- `hash = -0x1`: обычный `set` не использует поле кэшированного хэша.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/1_code_py314.tmpl -->
```python
s.show()
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/1_out_py314.tmpl -->
```
type: set
ptr: 0x765ed3e0d9a0
repr: {'d', 'a', 'c', 'b'}
sys.getsizeof: 216

+------------------------------------------------------+
|                 PySetObject *object                  |
+-------------+----------------+------+----------------+
| field       | type           | size | value          |
+-------------+----------------+------+----------------+
| ob_refcnt   | Py_ssize_t     | 8    | 6              |
| ob_type     | PyTypeObject * | 8    | 0xa8b480       |
| gc_head     | PyGC_Head      | 16   | PyGC_Head      |
| fill        | Py_ssize_t     | 8    | 4              |
| used        | Py_ssize_t     | 8    | 4              |
| mask        | Py_ssize_t     | 8    | 0x7            |
| hash        | Py_hash_t      | 8    | -0x1           |
| finger      | Py_ssize_t     | 8    | 0              |
| table       | setentry *     | 8    | 0x765ed3e0d9e0 |
| smalltable  | setentry[]     | 128  | 0x765ed3e0d9e0 |
| weakreflist | PyObject *     | 8    | NULL           |
+-------------+----------------+------+----------------+
| table_bytes |                | 0    |                |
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
| 0 || 0x0                 | NULL     ||      |
| 1 || 0x7e4d91970ccf55e1  | 0xae8380 ||  d   |
| 2 || 0x2291ac265dfacb2   | 0xae82f0 ||  a   |
| 3 || -0x6fb10cdb8628c9e6 | 0xae8350 ||  c   |
| 4 || 0x0                 | NULL     ||      |
| 5 || 0x0                 | NULL     ||      |
| 6 || -0x62799ab86c868b96 | 0xae8320 ||  b   |
| 7 || 0x0                 | NULL     ||      |
+---++---------------------+----------++------+

```
<!-- docsub: end #code -->

## 3. Pop

`pop()` удаляет произвольный элемент. Обратите внимание:

- `used: 4 => 3` — один активный элемент удалён.
- `fill` **не** меняется: `pop` помечает слот как `DUMMY`, а не
  освобождает его. Поэтому `fill` остаётся `4`, а `used` падает до `3`.
- `smalltable[N].hash` и `table[N].hash` изменились с реального хэша на
  `0xffffffffffffffff` — это `-1`, маркер `_PySet_Dummy`.
- `smalltable[N].key` и `table[N].key` стали `NULL`.
- `_info_values_table[N]` и `_info_values_smalltable[N]` стали `NULL`.
- `finger` изменился: это стартовый индекс для следующего поиска, и
  `pop` его обновляет.

Слот `DUMMY` пропускается при probing, но всё ещё считается в `fill`.
Resize произойдёт, когда `fill` превысит `mask/2`, а не когда `used`.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/2_code_py314.tmpl -->
```python
s.pop()
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/2_out_py314.tmpl -->
```
From: {'d', 'a', 'c', 'b'}
To:   {'a', 'c', 'b'}

Values changed:
  _info_values__smalltable[1]                                d => NULL
  _info_values__table[1]                                     d => NULL
  finger                                                     0 => 2
  smalltable[1].hash                        0x7e4d91970ccf55e1 => 0xffffffffffffffff
  smalltable[1].key                                   11436928 => NULL
  table[1].hash                             0x7e4d91970ccf55e1 => 0xffffffffffffffff
  table[1].key                                        11436928 => NULL
  used                                                       4 => 3

```
<!-- docsub: end #code -->

## 4. Clear

`clear()` удаляет все элементы. Обратите внимание:

- `fill: 4 => 0`, `used: 3 => 0` — множество пусто.
- Каждый `table[N].hash` и `smalltable[N].hash` становится `0x0`,
  каждый `key` — `NULL`. Маркер `DUMMY` от предыдущего `pop` заменяется
  на `EMPTY` (`hash = 0x0`, `key = NULL`).
- `_info_values_table[N]` и `_info_values_smalltable[N]` становятся
  `NULL` для всех слотов.

После `clear()` множество в том же состоянии, что и только что
созданное пустое множество: `fill = 0`, `used = 0`, все слоты пусты.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/3_code_py314.tmpl -->
```python
s.clear()
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_set/3_out_py314.tmpl -->
```
From: {'a', 'c', 'b'}
To:   set()

Values changed:
  _info_values__smalltable[2]                                a => NULL
  _info_values__smalltable[3]                                c => NULL
  _info_values__smalltable[6]                                b => NULL
  _info_values__table[2]                                     a => NULL
  _info_values__table[3]                                     c => NULL
  _info_values__table[6]                                     b => NULL
  fill                                                       4 => 0
  smalltable[1].hash                        0xffffffffffffffff => 0x0
  smalltable[2].hash                         0x2291ac265dfacb2 => 0x0
  smalltable[2].key                                   11436784 => NULL
  smalltable[3].hash                        0x904ef32479d7361a => 0x0
  smalltable[3].key                                   11436880 => NULL
  smalltable[6].hash                        0x9d8665479379746a => 0x0
  smalltable[6].key                                   11436832 => NULL
  table[1].hash                             0xffffffffffffffff => 0x0
  table[2].hash                              0x2291ac265dfacb2 => 0x0
  table[2].key                                        11436784 => NULL
  table[3].hash                             0x904ef32479d7361a => 0x0
  table[3].key                                        11436880 => NULL
  table[6].hash                             0x9d8665479379746a => 0x0
  table[6].key                                        11436832 => NULL
  used                                                       3 => 0

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md) — оглавление документации.
- [Условные обозначения](../legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
