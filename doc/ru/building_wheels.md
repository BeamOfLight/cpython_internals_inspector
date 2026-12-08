# Локальная сборка

[English](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/en/building_wheels.md) | [Русский](https://github.com/BeamOfLight/cpython_internals_inspector/blob/main/doc/ru/building_wheels.md)

Для локальной сборки wheel-пакета под конкретную версию Python используйте `cibuildwheel`. Это тот же инструмент, что применяется в CI, поэтому результат будет соответствовать тому, что в итоге публикуется.

## Предварительные требования

- Должен быть запущен **Docker** (или Podman). В Linux `cibuildwheel`
по умолчанию выполняет сборку внутри контейнера `manylinux`.
- `cibuildwheel` можно запустить без глобальной установки — с помощью `uvx`.

## Сборка для CPython 3.14 (Linux/macOS)

```bash
CIBW_BUILD="cp314-*" uvx cibuildwheel --output-dir wheelhouse
```

Полученный wheel-файл появляется в директории `wheelhouse/`, например:

```
wheelhouse/cpython_internals_inspector-0.1.0-cp314-cp314-manylinux...whl
```

## Сборка для другой версии

Подставьте нужную версию Python:

```bash
# CPython 3.13
CIBW_BUILD="cp313-*" uvx cibuildwheel --output-dir wheelhouse
```

## Примечания

- Селектор `CIBW_BUILD` переопределяет любые настройки `build` в файле `pyproject.toml`, поэтому собирается только запрошенная версия.
- Поскольку проект использует внутренние заголовочные файлы CPython (`Include/internal/pycore_dict.h`), собранный пакет (wheel) оказывается привязанным к конкретной версии CPython, для которой он был создан. Пакет, собранный для `cp313`, не будет работать в `cp314`, и наоборот.

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also.tmpl -->
## См. также

- [README](../../README.ru.md) — обзор проекта.
- [Репозиторий на GitHub.](https://github.com/BeamOfLight/cpython_internals_inspector)
<!-- docsub: end -->
