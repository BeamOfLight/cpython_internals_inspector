[English](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/en/examples/track_list.md) | [Русский](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/examples/track_list.md)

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
  ob_size                                           3 => 4
  repr                                      [1, 2, 3] => [1, 2, 3, 4]
Iterable item added:
  ob_item[3]                     {'ptr': 11370192, 'value': 4}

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
ptr: 0x70071ea99f80
repr: [1, 2, 3, 4]

+----------------------------------------------------------------------------------------------------------+
|                                           PyListObject *object                                           |
+-------------+-----------+----------------+---------------------------------------------------------------+
| type        | field     | value          | comment                                                       |
+-------------+-----------+----------------+---------------------------------------------------------------+
| Py_ssize_t  | ob_size   | 4              | Number of items in the list (len of the list).                |
| Py_ssize_t  | allocated | 4              | Number of slots allocated in ob_item[]. ob_size <= allocated. |
|             |           |                | Resize is triggered when ob_size == allocated.                |
| PyObject ** | ob_item   | 0x70071e510cf0 | Array of PyObject * pointers with allocated slots.            |
|             |           |                | Only the first ob_size slots are in use; the rest are NULL.   |
+-------------+-----------+----------------+---------------------------------------------------------------+

+------------------------------+
|      PyObject **ob_item      |
+---+----------+---------------+
| n | ptr      | comment_value |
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
  ob_size                                           4 => 3
  repr                                   [1, 2, 3, 4] => [1, 2, 3]
Iterable item removed:
  ob_item[3]                     {'ptr': 11370192, 'value': 4}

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
  ob_size                                           3 => 0
  allocated                                         4 => 0
  repr                                      [1, 2, 3] => []
  ob_item_ptr                          0x70071e510cf0 => NULL
Iterable item removed:
  ob_item[0]                     {'ptr': 11370096, 'value': 1}
  ob_item[1]                     {'ptr': 11370128, 'value': 2}
  ob_item[2]                     {'ptr': 11370160, 'value': 3}

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md)
- [README](../../README.ru.md) — обзор проекта.
- [Репозиторий на GitHub.](https://github.com/BeamOfLight/cpython_internals_inspector)
<!-- docsub: end -->
