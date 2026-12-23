[English](../../en/examples/track_list.md) | [Русский](track_list.md)

# Примеры ListTracker

`ListTracker` оборачивает `list` и печатает diff внутренней структуры
после каждой мутации. Diff использует тот же формат, что и `compare()`:
шапка `From:`/`To:` с `repr`, затем секции `Values changed:` и
`Iterable item removed:`.

О значении полей `_info_*` и разделителе `||` в таблицах массивов см.
[Условные обозначения](../legend.md).

## 1. Append

`ListTracker([1, 2, 3])`, затем `append(4)`. Обратите внимание:

- `ob_size: 3 => 4` — список вырос на один элемент.
- `ob_item[3]` в `Values changed:` — слот `3` был `NULL` и теперь
  содержит адрес (новый элемент).
- `*ob_item[3]` — разыменованное значение в слоте `3` изменилось с
  пустого на `4`.

У списка уже было `allocated = 4` до `append`, поэтому resize не
произошёл: слот `3` был зарезервирован и просто заполнился.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

l = cii.ListTracker([1,2,3])
l.append(4)
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/0_out_py314.tmpl -->
```
From: [1, 2, 3]
To:   [1, 2, 3, 4]

Values changed:
  *ob_item[3]                             NULL => 4
  ob_item[3]                              NULL => 0xad7ed0
  ob_refcnt                                  4 => 2
  ob_size                                    3 => 4

```
<!-- docsub: end #code -->

## 2. Show

`tracker.show()` печатает полный отчёт `inspect()` для обёрнутого
списка. Обратите внимание:

- `ob_size = 4`, `allocated = 4`: список заполнен, следующий `append`
  вызовет resize.
- `ob_item` имеет четыре строки, по одной на выделенный слот; все
  четыре используются (`NULL`-строки в конце нет).

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/1_code_py314.tmpl -->
```python
l.show()
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/1_out_py314.tmpl -->
```
type: list
ptr: 0x74b1e9b9e0c0
repr: [1, 2, 3, 4]
sys.getsizeof: 88

+-----------------------------------------------------------+
|                    PyListObject *object                   |
+------------------+----------------+------+----------------+
| field            | type           | size | value          |
+------------------+----------------+------+----------------+
| ob_refcnt        | Py_ssize_t     | 8    | 6              |
| ob_type          | PyTypeObject * | 8    | 0xa8ffc0       |
| gc_head          | PyGC_Head      | 16   | PyGC_Head      |
| ob_size          | Py_ssize_t     | 8    | 4              |
| allocated        | Py_ssize_t     | 8    | 4              |
| ob_item          | PyObject **    | 8    | 0x74b1ea4463b0 |
+------------------+----------------+------+----------------+
| ob_item_table    |                | 32   |                |
| base_struct_size |                | 56   |                |
+------------------+----------------+------+----------------+
| total_size       |                | 88   |                |
+------------------+----------------+------+----------------+

     +--------------------+
     | PyObject **ob_item |
+---++--------------------++------+
| n || ptr                || *ptr |
+---++--------------------++------+
| 0 || 0xad7e70           ||  1   |
| 1 || 0xad7e90           ||  2   |
| 2 || 0xad7eb0           ||  3   |
| 3 || 0xad7ed0           ||  4   |
+---++--------------------++------+

```
<!-- docsub: end #code -->

## 3. Pop

`pop()` удаляет последний элемент. Обратите внимание:

- `ob_size: 4 => 3` — один элемент удалён.
- `ob_item[3]` в `Values changed:` — слот `3` содержал адрес и теперь
  `NULL` (слот всё ещё выделен, но не используется).
- `*ob_item[3]` — разыменованное значение изменилось с `4` на пустое.
- `allocated` **не** меняется: `pop` не уменьшает ёмкость.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/2_code_py314.tmpl -->
```python
l.pop()
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/2_out_py314.tmpl -->
```
From: [1, 2, 3, 4]
To:   [1, 2, 3]

Values changed:
  *ob_item[3]                                4 => NULL
  ob_item[3]                          0xad7ed0 => NULL
  ob_size                                    4 => 3

```
<!-- docsub: end #code -->

## 4. Clear

`clear()` удаляет все элементы и освобождает массив `ob_item`.
Обратите внимание:

- `ob_size: 3 => 0`, `allocated: 4 => 0` — список пуст, ёмкость
  освобождена.
- `_info_ptr_ob_item` в `Values changed:` — адрес `ob_item` становится
  `NULL`, потому что массив освобождён.
- `Iterable item removed:` — каждый слот `0..3` перечислен со старым
  адресом и значением; слот `3` был `None` ещё до `clear`, поэтому его
  значение — `None`.

После `clear()` список в том же состоянии, что и только что созданный
пустой список: `ob_item` равен `NULL`, `allocated = 0`.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/3_code_py314.tmpl -->
```python
l.clear()
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_list/3_out_py314.tmpl -->
```
From: [1, 2, 3]
To:   []

Values changed:
  _info_ptr_ob_item                           0x74b1ea4463b0 => NULL
  _info_tsize_ob_item_table                               32 => 0
  allocated                                                4 => 0
  ob_size                                                  3 => 0
Iterable item removed:
  *ob_item[0]                                              1
  *ob_item[1]                                              2
  *ob_item[2]                                              3
  *ob_item[3]                                           None
  ob_item[0]                                        0xad7e70
  ob_item[1]                                        0xad7e90
  ob_item[2]                                        0xad7eb0
  ob_item[3]                                          'None'

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md) — оглавление документации.
- [Условные обозначения](../legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
