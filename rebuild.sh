#!/bin/bash
SCRIPT_DIR=$(dirname $(readlink -f $0))
set -e

rm -rf ${SCRIPT_DIR}/build/*
rm -f ${SCRIPT_DIR}/dist/*.whl

[ -f src/cpython_internals_inspector/c/pythoncapi_compat.h ] || \
  curl -L https://raw.githubusercontent.com/python/pythoncapi-compat/main/pythoncapi_compat.h \
       -o src/cpython_internals_inspector/c/pythoncapi_compat.h

source ${SCRIPT_DIR}/.venv/bin/activate
uv build --wheel
uv pip uninstall python-internal-inspector
uv pip install ${SCRIPT_DIR}/dist/*.whl
pytest tests -vv \
  --cov=cpython_internals_inspector \
  --cov-fail-under=100 \
  --cov-config=${SCRIPT_DIR}/pyproject.toml \
  --cov-report=term-missing \
  --cov-report=html
