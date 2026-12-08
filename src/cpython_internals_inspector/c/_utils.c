#include "_utils.h"


/* Добавляет в result общие поля для любого объекта:
 *   repr — repr(obj)
 *   ptr  — адрес объекта (PyLong или None)
 *   type  — строковое имя C-типа (например, "PyDictObject *")
 *   type_py — имя Python-типа (например, "dict")
 *
 * Возвращает 0 при успехе, -1 при ошибке.
 */
int
add_common_fields(PyObject *result, PyObject *obj, const char *type_name)
{
    /* repr */
    PyObject *repr = PyUnicode_FromFormat("%R", obj);
    if (repr == NULL ||
        PyDict_SetItemString(result, "_info_repr", repr) < 0) {
        Py_XDECREF(repr);
        return -1;
    }
    Py_DECREF(repr);

    /* ptr */
    PyObject *ptr = PyLong_FromVoidPtr((void *)obj);
    if (ptr == NULL ||
        PyDict_SetItemString(result, "_info_ptr", ptr) < 0) {
        Py_XDECREF(ptr);
        return -1;
    }
    Py_DECREF(ptr);

    /* type */
    PyObject *type_obj = PyUnicode_FromString(type_name);
    if (type_obj == NULL ||
        PyDict_SetItemString(result, "_info_type", type_obj) < 0) {
        Py_XDECREF(type_obj);
        return -1;
    }
    Py_DECREF(type_obj);

    /* type_py */
    PyObject *type_py = PyUnicode_FromString(Py_TYPE(obj)->tp_name);
    if (type_py == NULL ||
        PyDict_SetItemString(result, "_info_type_py", type_py) < 0) {
        Py_XDECREF(type_py);
        return -1;
    }
    Py_DECREF(type_py);

    return 0;
}


int
set_ptr_field(PyObject *parent, void *ptr, const char *name)
{
    PyObject *v;
    if (ptr != NULL) {
        v = PyLong_FromVoidPtr(ptr);
    } else {
        v = Py_None;
        Py_INCREF(v);
    }
    if (v == NULL || PyDict_SetItemString(parent, name, v) < 0) {
        Py_XDECREF(v);
        return -1;
    }
    Py_DECREF(v);
    return 0;
}
