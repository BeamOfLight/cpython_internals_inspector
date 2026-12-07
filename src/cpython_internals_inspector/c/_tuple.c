#include "_tuple.h"
#include "_utils.h"

/* ------------------------------------------------------------------ */
/* Построение элемента ob_item[]                                       */
/* ------------------------------------------------------------------ */

/* Создаёт словарь с данными из одного элемента ob_item. */
static PyObject *
build_tuple_item_dict(PyObject *item, Py_ssize_t idx)
{
    PyObject *entry = PyDict_New();
    if (entry == NULL) {
        return NULL;
    }

    /* idx */
    PyObject *v = PyLong_FromSsize_t(idx);
    if (v == NULL || PyDict_SetItemString(entry, "idx", v) < 0) {
        Py_XDECREF(v);
        Py_DECREF(entry);
        return NULL;
    }
    Py_DECREF(v);

    /* ptr + value */
    if (item != NULL) {
        if (set_ptr_field(entry, item, "ptr") < 0) {
            Py_DECREF(entry);
            return NULL;
        }
        if (PyDict_SetItemString(entry, "value", item) < 0) {
            Py_DECREF(entry);
            return NULL;
        }
    } else {
        /* Для валидного кортежа item не должен быть NULL,
         * но защитная ветка не вредит. */
        if (PyDict_SetItemString(entry, "ptr", Py_None) < 0 ||
            PyDict_SetItemString(entry, "value", Py_None) < 0) {
            Py_DECREF(entry);
            return NULL;
        }
    }

    return entry;
}

/* ------------------------------------------------------------------ */
/* Построение ob_item                                                  */
/* ------------------------------------------------------------------ */

/* Создаёт список записей из ob_item[].
 * tuple — указатель на PyTupleObject
 *
 * Возвращает новый список словарей или NULL при ошибке.
 */
static PyObject *
build_tuple_items_list(PyTupleObject *tuple)
{
    PyObject *result = PyList_New(0);
    if (result == NULL) {
        return NULL;
    }

    Py_ssize_t size = PyTuple_GET_SIZE((PyObject *)tuple);
    for (Py_ssize_t i = 0; i < size; i++) {
        PyObject *item = PyTuple_GET_ITEM((PyObject *)tuple, i);
        PyObject *entry = build_tuple_item_dict(item, i);
        if (entry == NULL) {
            Py_DECREF(result);
            return NULL;
        }
        if (PyList_Append(result, entry) < 0) {
            Py_DECREF(entry);
            Py_DECREF(result);
            return NULL;
        }
        Py_DECREF(entry);
    }

    return result;
}

/* ------------------------------------------------------------------ */
/* Построение get_tuple_structure                                      */
/* ------------------------------------------------------------------ */

PyObject *
get_tuple_structure(PyObject *self, PyObject *obj)
{
    if (!PyTuple_Check(obj)) {
        PyErr_SetString(PyExc_TypeError, "expected tuple");
        return NULL;
    }

    PyTupleObject *tuple = (PyTupleObject *)obj;

    PyObject *result = PyDict_New();
    if (result == NULL) {
        return NULL;
    }

    /* ob_size + type */
    SET_FIELD_WITH_TYPE(result, PyTuple_GET_SIZE(obj), ob_size,
                        PyLong_FromSsize_t, "Py_ssize_t");

    /* ob_item_ptr + type */
    if (set_ptr_field(result, tuple->ob_item, "ob_item_ptr") < 0) {
        goto error;
    }
    SET_FIELD_IN(result, "PyObject **", ob_item_type, PyUnicode_FromString);

    /* ob_item */
    PyObject *items_list = build_tuple_items_list(tuple);
    if (items_list == NULL) {
        goto error;
    }
    if (PyDict_SetItemString(result, "ob_item", items_list) < 0) {
        Py_DECREF(items_list);
        goto error;
    }
    Py_DECREF(items_list);

    return result;

error:
    Py_DECREF(result);
    return NULL;
}
