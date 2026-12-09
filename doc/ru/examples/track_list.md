[English](../../en/examples/track_list.md) | [Русский](track_list.md)

# Примеры с трекером для списков - ListTracker

## 1. Начало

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
Values changed:
  ob_size                                                     3 => 4
  _info_repr                                          [1, 2, 3] => [1, 2, 3, 4]
  ob_item[3]                                               NULL => 0xad7ed0
  _info_values_ob_item[3]                                  NULL => 4

```
<!-- docsub: end #code -->

## 2. Отображаем структуру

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
ptr: 0x7334acd9a0c0
repr: [1, 2, 3, 4]

+----------------------------------------------------------------------------------------------------------+
|                                           PyListObject *object                                           |
+-------------+-----------+----------------+---------------------------------------------------------------+
| type        | field     | value          | comment                                                       |
+-------------+-----------+----------------+---------------------------------------------------------------+
| Py_ssize_t  | ob_size   | 4              | Number of items in the list (len of the list).                |
| Py_ssize_t  | allocated | 4              | Number of slots allocated in ob_item[]. ob_size <= allocated. |
|             |           |                | Resize is triggered when ob_size == allocated.                |
| PyObject ** | ob_item   | 0x7334abe49350 | Array of PyObject * pointers with allocated slots.            |
|             |           |                | Only the first ob_size slots are in use; the rest are NULL.   |
+-------------+-----------+----------------+---------------------------------------------------------------+

+------------------------------+
|      PyObject **ob_item      |
+---+----------+---------------+
| n | value    | comment_value |
+---+----------+---------------+
| 0 | 0xad7e70 | 1             |
| 1 | 0xad7e90 | 2             |
| 2 | 0xad7eb0 | 3             |
| 3 | 0xad7ed0 | 4             |
+---+----------+---------------+

```
<!-- docsub: end #code -->

## 3. Извлекаем элемент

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
Values changed:
  ob_size                                                     4 => 3
  _info_repr                                       [1, 2, 3, 4] => [1, 2, 3]
  ob_item[3]                                           0xad7ed0 => NULL
  _info_values_ob_item[3]                                     4 => NULL

```
<!-- docsub: end #code -->

## 4. Очищаем множество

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
Values changed:
  ob_size                                                     3 => 0
  allocated                                                   4 => 0
  _info_repr                                          [1, 2, 3] => []
  _info_ptr_ob_item                              0x7334abe49350 => NULL
Iterable item removed:
  ob_item[0]                                    11370096
  ob_item[1]                                    11370128
  ob_item[2]                                    11370160
  ob_item[3]                                    None
  _info_values_ob_item[0]                       1
  _info_values_ob_item[1]                       2
  _info_values_ob_item[2]                       3
  _info_values_ob_item[3]                       None

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md)
- [README](../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
