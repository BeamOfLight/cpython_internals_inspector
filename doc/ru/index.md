# cpython_internals_inspector — документация

[English](../en/index.md) | [Русский](index.md)

Просмотр внутренних структур CPython (dict, set, list, tuple, int):
layout, указатели, эмуляция probing и diff после мутаций. Отчёты в виде
человекочитаемых таблиц PrettyTable. CPython 3.11–3.15, внутренние
заголовки, не стабильный API.

## Содержание

- [Условные обозначения](legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [API](api.md) — публичные функции и трекеры.
- [Поддерживаемые типы](supported_types.md) — матрица типов и поддержка версий.
- [Примеры](examples/index.md) — dict, set, list, tuple, int, compare, трекеры.
- [Локальная сборка wheel-файлов](building_wheels.md).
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

- [Индекс](index.md) — оглавление документации.
- [Условные обозначения](legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
