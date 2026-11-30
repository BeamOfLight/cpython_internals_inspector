#include "_utils.h"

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
