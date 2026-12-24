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
ptr: 0x76745569a0c0
repr: [1, 2, 3]
sys.getsizeof: 88

+------------------------------------------------------------+
|                    PyListObject *object                    |
+-------------------+----------------+------+----------------+
| field             | type           | size | value          |
+-------------------+----------------+------+----------------+
| ob_refcnt         | Py_ssize_t     | 8    | 5              |
| ob_type           | PyTypeObject * | 8    | 0xa8ffc0       |
| gc_head           | PyGC_Head      | 16   | PyGC_Head      |
| ob_size           | Py_ssize_t     | 8    | 3              |
| allocated         | Py_ssize_t     | 8    | 4              |
| ob_item           | PyObject **    | 8    | 0x76745571a3b0 |
+-------------------+----------------+------+----------------+
| ob_item_bytes     |                | 32   |                |
| base_struct_bytes |                | 56   |                |
+-------------------+----------------+------+----------------+
| total_size        |                | 88   |                |
+-------------------+----------------+------+----------------+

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
