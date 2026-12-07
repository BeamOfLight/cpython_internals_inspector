#ifndef cpython_internals_inspector_INT_H
#define cpython_internals_inspector_INT_H

#define PY_SSIZE_T_CLEAN
#include <Python.h>

/* Собирает информацию о PyLongObject и возвращает новый dict.
 * Вызывающий владеет ссылкой на возвращённый словарь.
 *
 * Набор полей зависит от версии CPython:
 *   3.11   — ob_size (знак + число цифр), ob_digit[]
 *   3.12+  — long_value.lv_tag (знак + число цифр), long_value.ob_digit[]
 */
PyObject *get_int_structure(PyObject *self, PyObject *obj);

#endif /* cpython_internals_inspector_INT_H */
