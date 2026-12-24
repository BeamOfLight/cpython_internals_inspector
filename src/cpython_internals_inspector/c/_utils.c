#include "_utils.h"


#if PY_VERSION_HEX >= 0x03080000
#  define CII_PYGC_HEAD_SIZE 16
#else
#  define CII_PYGC_HEAD_SIZE 24
#endif


int
add_gc_fields(PyObject *result, PyObject *obj)
{
    const char *value = PyObject_IS_GC(obj) ? "PyGC_Head" : "NULL";

    SET_FIELD_IN(result, value, gc_head, PyUnicode_FromString);
    SET_FIELD_TYPE_ONLY(result, gc_head, "PyGC_Head", CII_PYGC_HEAD_SIZE);

    return 0;

error:
    return -1;
}


/* Добавляет в result общие поля для любого объекта:
 *   repr      — repr(obj)
 *   ptr       — адрес объекта (PyLong или None)
 *   type      — строковое имя C-типа (например, "PyDictObject *")
 *   type_py   — имя Python-типа (например, "dict")
 *   ob_refcnt — счётчик ссылок (Py_ssize_t)
 *   ob_type   — адрес объекта типа (PyTypeObject *)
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
    SET_FIELD_IN(result, (void *)obj, _info_ptr, PyLong_FromVoidPtr);

    /* type */
    SET_FIELD_IN(result, type_name, _info_type, PyUnicode_FromString);

    /* type_py */
    SET_FIELD_IN(result, Py_TYPE(obj)->tp_name, _info_type_py, PyUnicode_FromString);

    /* ob_refcnt */
    SET_FIELD_WITH_TYPE(
        result, Py_REFCNT(obj), ob_refcnt, PyLong_FromSsize_t,
        "Py_ssize_t", sizeof(Py_ssize_t)
    );

    /* ob_type */
    if (set_ptr_field(result, (void *)Py_TYPE(obj), "_info_ptr__ob_type") < 0) {
        return -1;
    }
    SET_FIELD_TYPE_ONLY(result, ob_type, "PyTypeObject *", sizeof(PyTypeObject *));

    /* gc_head */
    if (add_gc_fields(result, obj) < 0) {
        return -1;
    }

    return 0;

error:
    return -1;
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
