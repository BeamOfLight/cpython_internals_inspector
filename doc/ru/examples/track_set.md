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
From: {'c', 'a', 'b'}
To:   {'c', 'a', 'd', 'b'}

Values changed:
  _info_values_smalltable[6]                             NULL => d
  _info_values_table[6]                                  NULL => d
  fill                                                      3 => 4
  smalltable[6].hash                                      0x0 => 0xca777928a3c8e92e
  smalltable[6].key                                      NULL => 11436928
  table[6].hash                                           0x0 => 0xca777928a3c8e92e
  table[6].key                                           NULL => 11436928
  used                                                      3 => 4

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
ptr: 0x7e85d640db60
repr: {'c', 'a', 'd', 'b'}

+------------------------------------------+
|           PySetObject *object            |
+------------+------------+----------------+
| type       | field      | value          |
+------------+------------+----------------+
| Py_ssize_t | fill       | 4              |
| Py_ssize_t | used       | 4              |
| Py_ssize_t | mask       | 0x7            |
| Py_hash_t  | hash       | -0x1           |
| Py_ssize_t | finger     | 0              |
| setentry * | table      | 0x7e85d640dba0 |
| setentry[] | smalltable | 0x7e85d640dba0 |
+------------+------------+----------------+

     +--------------------------------+
     |      setentry *smalltable      |
+---++---------------------+----------++------+
| n || hash                | key      || *key |
+---++---------------------+----------++------+
| 0 || 0x0                 | NULL     ||      |
| 1 || -0x531d20d8f9cc2b91 | 0xae8350 ||  c   |
| 2 || -0x4e320577c5b17ad6 | 0xae82f0 ||  a   |
| 3 || 0x0                 | NULL     ||      |
| 4 || 0x0                 | NULL     ||      |
| 5 || 0x0                 | NULL     ||      |
| 6 || -0x358886d75c3716d2 | 0xae8380 ||  d   |
| 7 || 0x20b94c79b0a3781f  | 0xae8320 ||  b   |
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
From: {'c', 'a', 'd', 'b'}
To:   {'a', 'd', 'b'}

Values changed:
  _info_values_smalltable[1]                                c => NULL
  _info_values_table[1]                                     c => NULL
  finger                                                    0 => 2
  smalltable[1].hash                       0xace2df270633d46f => 0xffffffffffffffff
  smalltable[1].key                                  11436880 => NULL
  table[1].hash                            0xace2df270633d46f => 0xffffffffffffffff
  table[1].key                                       11436880 => NULL
  used                                                      4 => 3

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
From: {'a', 'd', 'b'}
To:   set()

Values changed:
  _info_values_smalltable[2]                                a => NULL
  _info_values_smalltable[6]                                d => NULL
  _info_values_smalltable[7]                                b => NULL
  _info_values_table[2]                                     a => NULL
  _info_values_table[6]                                     d => NULL
  _info_values_table[7]                                     b => NULL
  fill                                                      4 => 0
  smalltable[1].hash                       0xffffffffffffffff => 0x0
  smalltable[2].hash                       0xb1cdfa883a4e852a => 0x0
  smalltable[2].key                                  11436784 => NULL
  smalltable[6].hash                       0xca777928a3c8e92e => 0x0
  smalltable[6].key                                  11436928 => NULL
  smalltable[7].hash                       0x20b94c79b0a3781f => 0x0
  smalltable[7].key                                  11436832 => NULL
  table[1].hash                            0xffffffffffffffff => 0x0
  table[2].hash                            0xb1cdfa883a4e852a => 0x0
  table[2].key                                       11436784 => NULL
  table[6].hash                            0xca777928a3c8e92e => 0x0
  table[6].key                                       11436928 => NULL
  table[7].hash                            0x20b94c79b0a3781f => 0x0
  table[7].key                                       11436832 => NULL
  used                                                      3 => 0

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md) — оглавление документации.
- [Условные обозначения](../legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
