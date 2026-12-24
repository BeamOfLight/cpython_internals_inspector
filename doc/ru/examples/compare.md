[English](../../en/examples/compare.md) | [Русский](compare.md)

# Примеры сравнения

`compare(obj1, obj2)` печатает diff двух снимков одного типа. Вывод
начинается с шапки `From:`/`To:`, показывающей `repr` обоих объектов,
затем идут секции с изменениями: `Values changed:`,
`Iterable item added:`, `Dictionary item added:`,
`Iterable item removed:`.

Поля, начинающиеся с `_info_`, — это метаданные, а не реальные поля
структуры; см. [Условные обозначения](../legend.md). По умолчанию
изменения только в `_info_*` скрыты (`show_info=False`), но
`_info_repr` всегда показывается в шапке.

Пример сравнивает два кортежа разной длины: `("a", "b")` и `(1,)`.
Обратите внимание:

- `From:`/`To:` — `repr` обоих объектов.
- `ob_size: 2 => 1` — кортеж уменьшился с двух элементов до одного.
- `ob_item[0]` в `Values changed:` — адрес в слоте `0` изменился
  (объект в слоте `0` другой).
- `*ob_item[0]` в `Values changed:` — значение в слоте `0` изменилось
  с `a` на `1`.
- `Iterable item removed:` с `ob_item[1]` и `*ob_item[1]` — слот `1`
  удалён; показаны его адрес и значение, «нового значения» нет.
- `ob_hash` в `Values changed:` — кэшированный хэш изменился (3.14+).
- `_info_ptr`, `_info_ptr_ob_item` — метаданные (адреса объекта и
  `ob_item`); они меняются, потому что объекты разные. Используйте
  `show_info=True`, чтобы оставить изменения только в `_info_*` в diff.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_compare/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

cii.compare(1, 100)
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_compare/0_out_py314.tmpl -->
```
From: 1
To:   100

Values changed:
  _info_ptr                                   0xad7e70 => 0xad8ad0
  _info_ptr__ob_digit                         0xad7e88 => 0xad8ae8
  ob_digit[0]                                        1 => 100

```
<!-- docsub: end #code -->

`Values changed:` перечисляет поля, которые есть в обоих снимках, но
имеют разные значения. `Iterable item removed:` перечисляет слоты
массива, которые есть в старом снимке и отсутствуют в новом. Для
удаления «нового значения» нет — показывается только старое. Если
сравнивать объекты разных Python-типов, `compare()` бросает
`TypeError` до вывода.

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md) — оглавление документации.
- [Условные обозначения](../legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
