[English](../../../en/examples/track_dict/index.md) | [Русский](index.md)

# Примеры DictTracker

`DictTracker` оборачивает `dict` и печатает diff внутренней структуры
после каждой мутации. Для `__getitem__`, `__setitem__` и `__delitem__`
он также печатает шаги probing перед diff.

- [Common](common.md) — add, set, pop, clear и переход `UNICODE` →
  `GENERAL`.
- [Probing](probing.md) — шаги probing для найденного, ненайденного и
  коллизирующего ключей.

О значении полей `_info_*` и разделителе `||` в таблицах массивов см.
[Условные обозначения](../../legend.md).

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples.tmpl -->
## См. также

- [Документация](../index.md)
- [README](../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
