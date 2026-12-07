#ifndef cpython_internals_inspector_SET_H
#define cpython_internals_inspector_SET_H

#define PY_SSIZE_T_CLEAN
#include <Python.h>

#if PY_VERSION_HEX >= 0x030D0000  /* Python 3.13+ */
#  include "pycore_setobject.h"
#else
   /* Python 3.11-3.12: _PySet_Dummy объявлен в публичном setobject.h */
#  include "setobject.h"
#endif

/* Собирает информацию о PySetObject и возвращает новый dict.
 * Вызывающий владеет ссылкой на возвращённый словарь.
 */
PyObject *get_set_structure(PyObject *self, PyObject *obj);

#endif /* cpython_internals_inspector_SET_H */
