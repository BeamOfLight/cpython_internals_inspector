
### 📄 `doc/ru/index.md`

```markdown
[English](../en/index.md) | [Русский](index.md)

# cpython_internals_inspector — документация

Инструмент для просмотра внутреннего устройства объектов CPython:
словарей, множеств и (в будущем) списков, кортежей и целых чисел.

## Содержание

- [API](api.md) — публичные функции и трекеры.
- [Поддерживаемые типы](supported_types.md) — матрица типов и поддержка версий.
- [Локальная сборка wheel-файлов](building_wheels.md).

## Быстрый старт

```python
import cpython_internals_inspector as cii

d = {"a": 1, "b": 2}
cii.show(d)
```

## См. также

[README](../../README.ru.md) — обзор проекта.
[Репозиторий на GitHub.](https://github.com/BeamOfLight/cpython_internals_inspector)
