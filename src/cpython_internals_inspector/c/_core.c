#define PY_SSIZE_T_CLEAN
#include <Python.h>

#include "_dict.h"
#include "_set.h"
#include "_utils.h"
#include "_list.h"
#include "_tuple.h"
#include "_int.h"


static PyObject *
cii_get_structure(PyObject *self, PyObject *obj)
{
    PyObject *result = NULL;
    const char *type_name = NULL;

    if (PyDict_Check(obj)) {
        result = get_dict_structure(NULL, obj);
        type_name = "PyDictObject *";
    }
    else if (PyAnySet_Check(obj)) {
        result = get_set_structure(NULL, obj);
        type_name = "PySetObject *";
    }
    else if (PyList_Check(obj)) {
        result = get_list_structure(NULL, obj);
        type_name = "PyListObject *";
    }
    else if (PyTuple_Check(obj)) {
        result = get_tuple_structure(NULL, obj);
        type_name = "PyTupleObject *";
    }
    else if (PyLong_Check(obj)) {
        result = get_int_structure(NULL, obj);
        type_name = "PyLongObject *";
    }
    else {
        PyErr_Format(PyExc_TypeError,
                     "get_structure() does not support type '%s' yet",
                     Py_TYPE(obj)->tp_name);
        return NULL;
    }

    if (result == NULL) {
        return NULL;
    }

    if (add_common_fields(result, obj, type_name) < 0) {
        Py_DECREF(result);
        return NULL;
    }

    return result;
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
