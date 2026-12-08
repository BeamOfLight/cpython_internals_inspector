# cpython_internals_inspector — документация

[English](../en/index.md) | [Русский](index.md)

Инструмент для просмотра внутреннего устройства объектов CPython:
словарей, множеств и (в будущем) списков, кортежей и целых чисел.

## Содержание

- [API](api.md) — публичные функции и трекеры.
- [Локальная сборка wheel-файлов](building_wheels.md).
- [Поддерживаемые типы](supported_types.md) — матрица типов и поддержка версий.
- [Разработка](development.md) — подготовка окружения.


## Быстрый старт

```python
import cpython_internals_inspector as cii

d = {"a": 1, "b": 2}
cii.show(d)
```

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also.tmpl -->
## См. также

- [Документация](index.md)
- [README](../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
