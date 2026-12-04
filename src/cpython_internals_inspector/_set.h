#ifndef cpython_internals_inspector_SET_H
#define cpython_internals_inspector_SET_H

#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include "pycore_setobject.h"

/* Собирает информацию о PySetObject и возвращает новый dict.
 * Вызывающий владеет ссылкой на возвращённый словарь.
 */
PyObject *get_set_structure(PyObject *self, PyObject *obj);

#endif /* cpython_internals_inspector_SET_H */
