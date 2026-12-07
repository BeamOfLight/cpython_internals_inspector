#ifndef cpython_internals_inspector_LIST_H
#define cpython_internals_inspector_LIST_H

#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include "pycore_list.h"

/* Собирает информацию о PyListObject и возвращает новый dict.
 * Вызывающий владеет ссылкой на возвращённый словарь.
 */
PyObject *get_list_structure(PyObject *self, PyObject *obj);

#endif /* cpython_internals_inspector_LIST_H */
