#!/bin/bash
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)

if find ${SCRIPT_DIR} -name '*.md' -type f -exec grep -l "docsub: exec" {} + | grep -q .; then
    echo "ERROR: docsub exec is not allowed" >&2
    exit 1
fi

find ${SCRIPT_DIR} -name "*.md" -type f -exec uv run docsub sync -i {} +

if grep -rn --include='*.md' --include='*.tmpl' 'Traceback' .; then
  echo "Ошибка: найдено слово Traceback в .md или .tmpl файлах" >&2
  exit 1
fi
