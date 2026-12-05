#define PY_SSIZE_T_CLEAN
#include <Python.h>

#include "_dict.h"
#include "_set.h"

static PyObject *
cii_get_structure(PyObject *self, PyObject *obj)
{
    if (PyDict_Check(obj)) {
        return get_dict_structure(NULL, obj);
    }
    if (PyAnySet_Check(obj)) {
        return get_set_structure(NULL, obj);
    }
    PyErr_Format(PyExc_TypeError,
                 "get_structure() does not support type '%s' yet",
                 Py_TYPE(obj)->tp_name);
    return NULL;
}


static PyMethodDef cii_methods[] = {
    {"get_structure", cii_get_structure, METH_O,
     "Get object structure."},
    {NULL, NULL, 0, NULL}
};

static struct PyModuleDef cii_module = {
    PyModuleDef_HEAD_INIT,
    "cpython_internals_inspector",
    "Memory layout analyzer for CPython objects.",
    -1,
    cii_methods
};

PyMODINIT_FUNC
PyInit__core(void)
{
    return PyModule_Create(&cii_module);
}
