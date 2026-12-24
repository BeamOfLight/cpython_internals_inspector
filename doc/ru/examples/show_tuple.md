[English](../../en/examples/show_tuple.md) | [Русский](show_tuple.md)

# Примеры кортежа

`tuple` неизменяем, поэтому у него нет поля `allocated`: `ob_size`
фиксирован при создании, и `ob_item` имеет ровно `ob_size` слотов.
Пустых слотов в конце нет, в отличие от `list`.

О значении полей `_info_*` и разделителе `||` в таблицах массивов см.
[Условные обозначения](../legend.md).

`cii.show((1, 2, 3))` — обратите внимание:

- `ob_size = 3`: три элемента, фиксированы при создании.
- `ob_item` имеет ровно `ob_size` строк (не `allocated`, в отличие от
  `list`), потому что отдельной ёмкости `allocated` нет.
- `*ptr` показывает разыменованные значения: `1`, `2`, `3`.

На 3.14+ есть также `ob_hash`: кэшированный хэш кортежа (`-1`, если не
вычислен). На 3.11–3.13 `ob_hash` отсутствует.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_tuple/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show((1,2,3))
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_tuple/0_out_py314.tmpl -->
```
type: tuple
ptr: 0x7ae0439161b0
repr: (1, 2, 3)
sys.getsizeof: 72

+------------------------------------------------------------+
|                   PyTupleObject *object                    |
+-------------------+----------------+------+----------------+
| field             | type           | size | value          |
+-------------------+----------------+------+----------------+
| ob_refcnt         | Py_ssize_t     | 8    | 6              |
| ob_type           | PyTypeObject * | 8    | 0xa9a120       |
| gc_head           | PyGC_Head      | 16   | PyGC_Head      |
| ob_size           | Py_ssize_t     | 8    | 3              |
| ob_item           | PyObject **    | 8    | 0x7ae0439161d0 |
+-------------------+----------------+------+----------------+
| ob_item_bytes     |                | 24   |                |
| base_struct_bytes |                | 48   |                |
+-------------------+----------------+------+----------------+
| total_size        |                | 72   |                |
+-------------------+----------------+------+----------------+

     +--------------------+
     | PyObject **ob_item |
+---++--------------------++------+
| n || ptr                || *ptr |
+---++--------------------++------+
| 0 || 0xad7e70           ||  1   |
| 1 || 0xad7e90           ||  2   |
| 2 || 0xad7eb0           ||  3   |
+---++--------------------++------+

```
<!-- docsub: end #code -->

В таблице `ob_item` ровно `ob_size` строк, по одной на элемент.
`NULL`-строки в конце нет, потому что у `tuple` нет запасной ёмкости:
размер фиксирован при создании. На 3.14+ таблица объекта показала бы
также `ob_hash` — кэшированный хэш кортежа.

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md) — оглавление документации.
- [Условные обозначения](../legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
