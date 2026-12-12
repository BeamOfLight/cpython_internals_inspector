[English](../../en/examples/show_list.md) | [Русский](show_list.md)

# Примеры списка

У `list` два размера: `ob_size` (число используемых элементов) и
`allocated` (число выделенных слотов в `ob_item[]`). Когда
`ob_size == allocated`, следующий `append` вызывает resize.

О значении полей `_info_*` и разделителе `||` в таблицах массивов см.
[Условные обозначения](../legend.md).

`cii.show([1, 2, 3])` — обратите внимание:

- `ob_size = 3`, `allocated = 4`: три элемента используются, четыре
  слота выделены. Следующий `append` вызовет resize.
- `ob_item` имеет `allocated` строк (по одной на выделенный слот).
  Слоты `0..ob_size-1` содержат адреса, слоты
  `ob_size..allocated-1` — `NULL` (выделены, но не используются).
- `*ptr` показывает разыменованное значение для каждого слота: для
  используемых слотов это значение элемента, для `NULL`-слота пусто.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_list/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show([1,2,3])
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_list/0_out_py314.tmpl -->
```
type: list
ptr: 0x7bb99549a0c0
repr: [1, 2, 3]

+-------------------------------------------------------------------------------------+
|                                 PyListObject *object                                |
+-------------+-----------+----------------+------------------------------------------+
| type        | field     | value          | comment                                  |
+-------------+-----------+----------------+------------------------------------------+
| Py_ssize_t  | ob_size   | 3              | Number of items in the list (len of the  |
|             |           |                | list).                                   |
| Py_ssize_t  | allocated | 4              | Number of slots allocated in ob_item[].  |
|             |           |                | ob_size <= allocated. Resize is          |
|             |           |                | triggered when ob_size == allocated.     |
| PyObject ** | ob_item   | 0x7bb994585330 | Array of PyObject * pointers with        |
|             |           |                | allocated slots. Only the first ob_size  |
|             |           |                | slots are in use; the rest are NULL.     |
+-------------+-----------+----------------+------------------------------------------+

     +--------------------+
     | PyObject **ob_item |
+---++--------------------++------+
| n || ptr                || *ptr |
+---++--------------------++------+
| 0 || 0xad7e70           ||  1   |
| 1 || 0xad7e90           ||  2   |
| 2 || 0xad7eb0           ||  3   |
| 3 || NULL               ||      |
+---++--------------------++------+

```
<!-- docsub: end #code -->

В таблице `ob_item` `allocated` строк, а не `ob_size` строк. Последняя
строка (`n = ob_size`) — `NULL`, это слот, зарезервированный под
будущий `append`. Если добавить четвёртый элемент, `ob_size` станет
`4`, `allocated` останется прежним (resize ещё не произошёл), и
последняя строка получит адрес. Resize произойдёт только когда
`ob_size` достигнет `allocated` (например, после пятого `append`), и
`allocated` вырастет.

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md) — оглавление документации.
- [Условные обозначения](../legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
