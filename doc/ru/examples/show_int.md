[English](../../en/examples/show_int.md) | [Русский](show_int.md)

# Примеры целого числа

`int` хранится как знак плюс массив цифр в основании
`2**bits_per_digit` (`30` на большинстве платформ, `15` на некоторых).
Layout изменился в 3.12: 3.11 хранит `ob_size` и `ob_digit` напрямую,
а 3.12+ упаковывает их в `_PyLongValue long_value` с полем `lv_tag`.
Пример ниже использует 3.14, поэтому показан компактный layout.

О значении полей `_info_*` и разделителе `||` в таблицах массивов см.
[Условные обозначения](../legend.md).

`cii.show(100)` — обратите внимание:

- `layout = compact`: layout 3.12+, с `lv_tag`.
- `lv_tag`: упакованное значение. Младшие два бита — знак, остальное —
  количество цифр. Для `100` знак положительный, количество цифр — `1`.
- `ndigits = 1`, `digit_size = 4`, `bits_per_digit = 30`: одна
  30-битная цифра, хранится в 4 байтах.
- В `ob_digit` один элемент, `100`, потому что `100 < 2**30`.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_int/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.show(100)
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_show_int/0_out_py314.tmpl -->
```
type: int
ptr: 0xad8ad0
repr: 100

+--------------------------------------------------------------------------------------+
|                                 PyLongObject *object                                 |
+-----------+--------------------+----------+------------------------------------------+
| type      | field              | value    | comment                                  |
+-----------+--------------------+----------+------------------------------------------+
| digit *   | ob_digit           | 0xad8ae8 | Array of digits (base 2**PyLong_SHIFT).  |
|           |                    |          | The least significant digit is           |
|           |                    |          | ob_digit[0].                             |
| uintptr_t | lv_tag             | 12       | uintptr_t lv_tag (3.12+ only):           |
+-----------+--------------------+----------+------------------------------------------+
|           | digit_size         | 4        | Size of one digit in bytes               |
|           |                    |          | (sizeof(digit)).                         |
|           | ndigits            | 1        | Number of digits in ob_digit[].          |
|           | layout             | compact  | Internal layout of PyLongObject: compact |
|           |                    |          | (_PyLongValue with lv_tag)               |
|           | bits_per_digit     | 30       | Number of bits per digit (PyLong_SHIFT). |
|           |                    |          | 30 on most platforms, 15 on some.        |
|           | sign               | 0        | Sign: 0 — positive, 1 — zero, 2 —        |
|           |                    |          | negative.                                |
|           | lv_tag_digit_count | 1        | Digit count extracted from lv_tag        |
|           |                    |          | (lv_tag >> 3).                           |
|           | lv_tag_sign_bits   | 0        | Sign bits extracted from lv_tag (lv_tag  |
|           |                    |          | & 3).                                    |
+-----------+--------------------+----------+------------------------------------------+

     +-----------------+
     | digit *ob_digit |
+---++-----------------+
| n || digit           |
+---++-----------------+
| 0 || 100             |
+---++-----------------+

```
<!-- docsub: end #code -->

`lv_tag_digit_count` и `lv_tag_sign_bits` — раскодированные части
`lv_tag`: количество — это `lv_tag >> 3`, знак — `lv_tag & 3`.
`ndigits` и `sign` — те же значения, вычисленные независимо из
`lv_tag`, поэтому они совпадают. На 3.11 таблица показала бы
`ob_size` вместо `lv_tag`, а `layout` был бы
`legacy (ob_size + ob_digit)`.

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md) — оглавление документации.
- [Условные обозначения](../legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
