#!/bin/bash
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)

# Директории, которые не должны попадать в обработку docsub.
PRUNE_DIRS=(
    ".venv"
    "build"
    "dist"
    "node_modules"
    ".git"
    "src/cpython_internals_inspector.egg-info"
)

# Собираем аргументы -path ... -prune -o для find.
PRUNE_ARGS=()
for dir in "${PRUNE_DIRS[@]}"; do
    PRUNE_ARGS+=(-path "${SCRIPT_DIR}/${dir}" -prune -o)
done

# Проверка: docsub exec запрещён.
if find "${SCRIPT_DIR}" "${PRUNE_ARGS[@]}" -name '*.md' -type f \
        -exec grep -l "docsub: exec" {} + | grep -q .; then
    echo "ERROR: docsub exec is not allowed" >&2
    exit 1
fi

# Обработка docsub.
find "${SCRIPT_DIR}" "${PRUNE_ARGS[@]}" -name "*.md" -type f \
    -exec uv run docsub sync -i {} +

# Проверка: в .md/.tmpl не должно быть слова Traceback.
if grep -rn --include='*.md' --include='*.tmpl' \
        --exclude-dir=.venv \
        --exclude-dir=build \
        --exclude-dir=dist \
        --exclude-dir=node_modules \
        --exclude-dir=.git \
        'Traceback' "${SCRIPT_DIR}"; then
    echo "Ошибка: найдено слово Traceback в .md или .tmpl файлах" >&2
    exit 1
fi
