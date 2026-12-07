#!/bin/bash
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)

# 1. Очистка артефактов сборки
rm -rf "${SCRIPT_DIR}/build/"*
rm -f "${SCRIPT_DIR}/dist/"*.whl

# 2. Скачивание pythoncapi_compat.h, если его нет
COMPAT_H="${SCRIPT_DIR}/src/cpython_internals_inspector/c/pythoncapi_compat.h"
if [ ! -f "${COMPAT_H}" ]; then
    curl -L https://raw.githubusercontent.com/python/pythoncapi-compat/main/pythoncapi_compat.h \
         -o "${COMPAT_H}"
fi

# 3. Активация окружения
source "${SCRIPT_DIR}/.venv/bin/activate"

# 4. Сборка wheel
uv build --wheel

# 5. Удаление ВСЕХ возможных вариантов имени пакета
#    (на случай, если раньше ставился под другим именем)
uv pip uninstall -y cpython-internals-inspector cpython_internals_inspector \
    || true

# 6. Установка свежего wheel с --force-reinstall, чтобы гарантированно
#    перезаписать файлы в site-packages
uv pip install --force-reinstall "${SCRIPT_DIR}/dist/"*.whl

# 7. Проверка, что установлен именно свежий модуль
python -c "import cpython_internals_inspector; print(cpython_internals_inspector.__file__)"
python -c "from cpython_internals_inspector.formatters.fmt_tuple import inspect_tuple; print('fmt_tuple OK')"

# 8. Запуск тестов
pytest "${SCRIPT_DIR}/tests" -vv \
    --cov=cpython_internals_inspector \
    --cov-fail-under=100 \
    --cov-config="${SCRIPT_DIR}/pyproject.toml" \
    --cov-report=term-missing \
    --cov-report=html
