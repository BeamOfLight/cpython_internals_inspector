#ifndef cpython_internals_inspector_TUPLE_H
#define cpython_internals_inspector_TUPLE_H

#define PY_SSIZE_T_CLEAN
#include <Python.h>

/* Собирает информацию о PyTupleObject и возвращает новый dict.
 * Вызывающий владеет ссылкой на возвращённый словарь.
 */
PyObject *get_tuple_structure(PyObject *self, PyObject *obj);

#endif /* cpython_internals_inspector_TUPLE_H */
